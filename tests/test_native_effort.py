from pathlib import Path
import unittest
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from native_effort import find_control, find_scaled_control, panel_visible, slider_thumb


class NativeEffortTests(unittest.TestCase):
    def setUp(self):
        assets = Path(__file__).resolve().parents[1] / 'assets'
        self.mic_image = Image.open(assets / 'microphone.png')
        self.arrow_image = Image.open(assets / 'effort-chevron.png')
        self.mic = np.asarray(self.mic_image, dtype='float32'); self.mic -= self.mic.mean()
        self.arrow = np.asarray(self.arrow_image, dtype='float32'); self.arrow -= self.arrow.mean()

    def add_control(self, image, x, y):
        draw = ImageDraw.Draw(image)
        draw.ellipse((x-14,y-14,x+13,y+13), fill='white')
        draw.rectangle((x-5,y-5,x+5,y+5), fill=(45,45,45))
        image.paste(self.mic_image,(x-43,y-10))
        image.paste(self.arrow_image,(x-74,y-6))

    def test_light_theme_control_is_detected(self):
        image = Image.new('RGB',(900,500),(45,45,45))
        self.add_control(image,700,450)
        image = ImageOps.invert(image)
        self.assertEqual(find_control(image,self.mic,self.arrow),(700,450))

    def test_zoomed_controls_in_both_themes(self):
        for light in (False, True):
            for scale in (1.2, 1.5):
                with self.subTest(light=light, scale=scale):
                    image = Image.new('RGB',(900,500),(45,45,45))
                    self.add_control(image,700,450)
                    if light:
                        image = ImageOps.invert(image)
                    image = image.resize((round(900*scale),round(500*scale)),Image.Resampling.LANCZOS)
                    control = find_scaled_control(image,self.mic,self.arrow,preferred=scale)
                    self.assertIsNotNone(control)
                    self.assertAlmostEqual(control[0],700*scale,delta=2)
                    self.assertAlmostEqual(control[1],450*scale,delta=2)

    def test_light_background_is_not_an_open_slider(self):
        image = Image.new('RGB',(900,500),'white')
        self.assertFalse(panel_visible(image,(700,450)))

    def test_finds_verified_control_at_different_positions(self):
        for x in (400,700):
            image = Image.new('RGB',(900,500),(45,45,45))
            self.add_control(image,x,450)
            self.assertEqual(find_control(image,self.mic,self.arrow),(x,450))

    def test_blank_view_and_unrelated_circle_are_rejected(self):
        image = Image.new('RGB',(900,500),(45,45,45))
        self.assertIsNone(find_control(image,self.mic,self.arrow))
        ImageDraw.Draw(image).ellipse((686,436,713,463),fill='white')
        self.assertIsNone(find_control(image,self.mic,self.arrow))

    def test_ambiguous_multiple_composers_are_rejected(self):
        image = Image.new('RGB',(900,500),(45,45,45))
        self.add_control(image,400,450);self.add_control(image,750,450)
        self.assertIsNone(find_control(image,self.mic,self.arrow))

    def test_open_slider_thumb_is_recognized(self):
        image = Image.new('RGB',(900,500),(45,45,45))
        self.add_control(image,700,450)
        self.assertFalse(panel_visible(image,(700,450)))
        ImageDraw.Draw(image).ellipse((486,389,513,416),fill='white')
        self.assertTrue(panel_visible(image,(700,450)))

    def test_disabled_send_button_in_empty_chat(self):
        for light in (False, True):
            with self.subTest(light=light):
                image = Image.new('RGB', (900, 500), (45, 45, 45))
                self.add_control(image, 700, 450)
                draw = ImageDraw.Draw(image)
                draw.ellipse((686, 436, 713, 463), fill=(155, 155, 155))
                draw.rectangle((695, 445, 705, 455), fill=(45, 45, 45))
                if light:
                    image = ImageOps.invert(image)
                self.assertEqual(find_control(image, self.mic, self.arrow), (700, 450))

    def test_chat_slider_thumb_at_both_endpoints(self):
        for x in (487, 691):
            image = Image.new('RGB', (900, 500), (45, 45, 45))
            ImageDraw.Draw(image).ellipse((x - 14, 389, x + 13, 416), fill='white')
            thumb = slider_thumb(image, (700, 450))
            self.assertIsNotNone(thumb)
            self.assertAlmostEqual(thumb[0], x, delta=1)
            self.assertTrue(panel_visible(image, (700, 450)))

    def test_multiple_slider_thumbs_are_rejected(self):
        image = Image.new('RGB', (900, 500), (45, 45, 45))
        draw = ImageDraw.Draw(image)
        for x in (487, 691):
            draw.ellipse((x - 14, 389, x + 13, 416), fill='white')
        self.assertIsNone(slider_thumb(image, (700, 450)))
