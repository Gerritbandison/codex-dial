from pathlib import Path
import time


def similarity(patch, template):
    import numpy as np
    if patch.shape != template.shape:
        return 0.0
    a = patch.astype('float32').ravel()
    b = template.ravel()
    a = a - a.mean()
    denominator = float(np.linalg.norm(a) * np.linalg.norm(b))
    return float(np.dot(a, b) / denominator) if denominator else 0.0


def find_control(image, microphone, chevron):
    import numpy as np
    gray = np.asarray(image.convert('L'))
    height, width = gray.shape
    matches = []
    for bright in (True, False):
        candidates = set()
        for y in range(max(height // 3, height - 100), height):
            row = gray[y] > 110 if bright else gray[y] < 190
            changes = np.diff(np.pad(row.astype('int8'), (1, 1)))
            starts, ends = np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)
            for left, right in zip(starts, ends):
                if 16 <= right - left <= 40:
                    x = int((left + right - 1) / 2)
                    for cy in range(max(10, y - 12), min(height - 11, y + 13)):
                        candidates.add((x, cy)); candidates.add((x + 1, cy))
            if len(candidates) > 15000:
                candidates.clear()
                break
        sign = 1 if bright else -1
        for x, y in candidates:
            if x < 88:
                continue
            circle = gray[y - 11:y + 12, x - 11:x + 12]
            mask = circle > 110 if bright else circle < 190
            if circle.shape != (23, 23) or not .35 <= float(mask.mean()) <= .95:
                continue
            arrow = sign * similarity(gray[y - 6:y + 6, x - 74:x - 61], chevron)
            if arrow < .74:
                continue
            mic = max(sign * similarity(gray[y - 10 + dy:y + 10 + dy, x - 43:x - 28], microphone) for dy in (-1, 0, 1))
            if mic < .82:
                continue
            matches.append((mic + arrow, x, y))
    if not matches:
        return None
    matches.sort(reverse=True)
    _, x, y = matches[0]
    if any(abs(a - x) > 20 or abs(b - y) > 20 for _, a, b in matches):
        return None
    return x, y


def find_scaled_control(image, microphone, chevron, preferred=1.0):
    from PIL import Image
    scales = dict.fromkeys([preferred, 1.0, 1.2, 1.25, 1.5, 1.1, .9, 2.0])
    for scale in scales:
        normalized = image if scale == 1 else image.resize((round(image.width / scale), round(image.height / scale)), Image.Resampling.LANCZOS)
        control = find_control(normalized, microphone, chevron)
        if control is not None:
            return round(control[0] * scale), round(control[1] * scale), scale
    return None


def slider_thumb(image, control):
    import numpy as np
    from PIL import Image
    x, y = control[:2]
    scale = control[2] if len(control) > 2 else 1.0
    if scale != 1:
        image = image.resize((round(image.width / scale), round(image.height / scale)), Image.Resampling.LANCZOS)
        x, y = round(x / scale), round(y / scale)
    gray = np.asarray(image.convert('L'))
    left, top = max(0, x - 280), max(0, y - 57)
    region = gray[top:max(0, y - 37), left:min(image.width, x + 25)] > 252
    centers = []
    for row in region:
        changes = np.diff(np.pad(row.astype('int8'), (1, 1)))
        starts, ends = np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)
        centers.extend((a + b - 1) / 2 for a, b in zip(starts, ends) if 18 <= b - a <= 34)
    if len(centers) < 6 or max(centers) - min(centers) > 5:
        return None
    return round((left + float(np.median(centers))) * scale), round((y - 47) * scale)


def panel_visible(image, control):
    return slider_thumb(image, control) is not None


class NativeEffort:
    def __init__(self, focus):
        import numpy as np
        from PIL import Image
        assets = Path(__file__).resolve().parent / 'assets'
        self.microphone = np.asarray(Image.open(assets / 'microphone.png').convert('L'), dtype='float32')
        self.chevron = np.asarray(Image.open(assets / 'effort-chevron.png').convert('L'), dtype='float32')
        self.microphone -= self.microphone.mean()
        self.chevron -= self.chevron.mean()
        self.focus = focus
        self.last_attempt = float('-inf')
        self.scale = 1.0

    def show(self, toggle=False, direction=None):
        from Xlib import X, XK, protocol
        from PIL import Image
        if not self.focus.active() or (not toggle and direction is None and time.monotonic() - self.last_attempt < .5):
            return False
        self.last_attempt = time.monotonic()
        display = self.focus.connection
        root = display.screen().root
        if root.query_pointer().mask & (X.Button1Mask | X.Button2Mask | X.Button3Mask):
            return False
        prop = root.get_full_property(display.intern_atom('_NET_ACTIVE_WINDOW'), X.AnyPropertyType)
        window = display.create_resource_object('window', prop.value[0])
        geometry = window.get_geometry()
        raw = window.get_image(0, 0, geometry.width, geometry.height, X.ZPixmap, 0xffffffff)
        image = Image.frombytes('RGB', (geometry.width, geometry.height), raw.data, 'raw', 'BGRX')
        control = find_scaled_control(image, self.microphone, self.chevron, self.scale)
        if control is None:
            return False
        self.scale = control[2]
        if not toggle and direction is None and panel_visible(image, control):
            return True
        if not self.focus.active() or root.get_full_property(display.intern_atom('_NET_ACTIVE_WINDOW'), X.AnyPropertyType).value[0] != window.id:
            return False
        def still_active():
            return self.focus.active() and root.get_full_property(display.intern_atom('_NET_ACTIVE_WINDOW'), X.AnyPropertyType).value[0] == window.id

        def click(x, y):
            if not still_active():
                return False
            origin = root.translate_coords(window, 0, 0)
            for kind in (protocol.event.ButtonPress, protocol.event.ButtonRelease):
                event = kind(time=X.CurrentTime, root=root, window=window, child=X.NONE,
                             root_x=origin.x + x, root_y=origin.y + y, event_x=x, event_y=y,
                             state=0, same_screen=1, detail=1)
                window.send_event(event, event_mask=X.ButtonPressMask if kind is protocol.event.ButtonPress else X.ButtonReleaseMask, propagate=False)
            display.sync()
            return True

        if direction is None:
            return click(round(control[0] - 88 * self.scale), control[1])
        thumb = slider_thumb(image, control)
        if thumb is None:
            if not click(round(control[0] - 88 * self.scale), control[1]):
                return False
            deadline = time.monotonic() + .4
            while time.monotonic() < deadline:
                time.sleep(.04)
                if not still_active():
                    return False
                raw = window.get_image(0, 0, geometry.width, geometry.height, X.ZPixmap, 0xffffffff)
                image = Image.frombytes('RGB', (geometry.width, geometry.height), raw.data, 'raw', 'BGRX')
                thumb = slider_thumb(image, control)
                if thumb is not None:
                    break
        if thumb is None or not click(*thumb):
            return False
        time.sleep(.02)
        if not still_active():
            return False
        code = display.keysym_to_keycode(XK.string_to_keysym('Right' if direction == 'increase' else 'Left'))
        for kind in (protocol.event.KeyPress, protocol.event.KeyRelease):
            event = kind(time=X.CurrentTime, root=root, window=window, child=X.NONE,
                         root_x=0, root_y=0, event_x=0, event_y=0,
                         state=0, same_screen=1, detail=code)
            window.send_event(event, event_mask=X.KeyPressMask if kind is protocol.event.KeyPress else X.KeyReleaseMask, propagate=False)
        display.flush()
        return True
