import unittest
from unittest.mock import patch

import ime_engine as e
from main import STYLE, Dashboard, QApplication

app = QApplication.instance() or QApplication([])
app.setStyleSheet(STYLE)


class Tests(unittest.TestCase):
    def test_legacy(self):
        converter = e.Converter()
        for name in ("krutidev", "chanakya"):
            for word in ("नमस्ते", "भारत", "हिंदी", "कि", "क्षेत्र"):
                encoded = converter.convert("devanagari", name, word)
                self.assertNotEqual(encoded, word)
                self.assertEqual(converter.convert(name, "devanagari", encoded), word)

    def test_incomplete_legacy_input(self):
        converter = e.Converter()
        for source in ("krutidev", "chanakya"):
            self.assertIsInstance(converter.convert(source, "devanagari", " Z"), str)
        for text in ("ि", "िि", "कर्"):
            self.assertIsInstance(converter.convert("devanagari", "krutidev", text), str)

    def test_languages(self):
        self.assertEqual(len(e.LANG), 13)
        for language in e.LANG:
            self.assertTrue(e.phonetic("namaste", language))
            self.assertFalse(e.mapped(language, e.LAYOUTS[1], "k", False).isascii())
            for layout in e.LAYOUTS:
                for k in e.KEYS:
                    for shift in (True, False):
                        self.assertTrue(e.mapped(language, layout, k, shift))
        self.assertEqual(e.translate("भारत", "devanagari", "gujarati"), "ભારત")

    @patch("ime_engine.password", return_value=False)
    @patch("ime_engine.focus", return_value=1)
    @patch("ime_engine.send")
    def test_typing(self, send, focus, password):
        m = e.IME()
        for layout, keys, word in zip(
            e.LAYOUTS, ["namaste", "k", "fd", "fd"], ["नमस्ते ", "क", "कि ", "कि "]
        ):
            m.select(layout=layout)
            for k in keys:
                self.assertTrue(m.process(e.VK[k]))
            if m.keys:
                m.process(32)
            send.assert_called_with(word)
        m.select(layout=e.LAYOUTS[0])
        m.process(65)
        focus.return_value = 2
        self.assertFalse(m.process(32))
        self.assertFalse(m.keys)

    @patch("ime_engine.password", return_value=False)
    @patch("ime_engine.focus", return_value=1)
    @patch("ime_engine.send")
    def test_edit_and_commit(self, send, focus, password):
        m = e.IME()
        m.select()
        for char in "namastex":
            m.process(e.VK[char])
        self.assertTrue(m.process(8))
        self.assertEqual(m.preview(), "नमस्ते")
        self.assertTrue(m.process(13))
        send.assert_called_once_with("नमस्ते" + chr(13))
        m.process(65)
        self.assertTrue(m.process(27))
        self.assertEqual(m.keys, "")
        send.assert_called_once()

    @patch("ime_engine.password", return_value=True)
    @patch("ime_engine.focus", return_value=1)
    @patch("ime_engine.send")
    def test_password_field(self, send, focus, password):
        m = e.IME()
        m.select()
        self.assertFalse(m.process(65))
        self.assertFalse(m.keys)
        send.assert_not_called()

    def test_layout_fallback(self):
        m = e.IME()
        m.select(layout="Remington CBI")
        m.select(lang="Tamil")
        self.assertEqual(m.layout, "Phonetic")

    def test_windows_profiles(self):
        import windows_profiles as wp

        m = e.IME()
        s = wp.Switcher(m)
        s.native = False
        s.pair = True
        s.observe(wp.US)
        s.watch()
        s.observe(wp.INDIA)
        self.assertTrue(m.active)
        s.watch()
        s.observe(wp.US)
        self.assertFalse(m.active)
        s.native = True
        s.pair = False
        s.observe("UniLipi")
        self.assertTrue(m.active)
        s.observe(wp.INDIA)
        self.assertFalse(m.active)

    def test_shortcuts(self):
        m = e.IME()
        seen = []
        m.win_space.connect(lambda: seen.append("win"))
        m.switch_list.connect(lambda: seen.append("alt"))
        key = (e.c.c_uint * 3)(32, 0, 0)
        address = e.c.addressof(key)
        with patch.object(e.user, "CallNextHookEx", return_value=0) as forward:
            for win in (91, 92):
                with patch("ime_engine.down", side_effect=lambda k: k == win):
                    self.assertEqual(m.hook(0, 256, address), 0)
            self.assertEqual(forward.call_count, 2)
            with patch("ime_engine.down", side_effect=lambda k: k in (18, 91)):
                for _ in range(2):
                    self.assertEqual(m.hook(0, 256, address), 1)
                self.assertTrue(m.active)
                key[2] = 128
                self.assertEqual(m.hook(0, 257, address), 1)
        self.assertEqual(seen, ["win", "win", "alt"])

    def test_compact_bar(self):
        w = Dashboard()
        w.bar.adjustSize()
        self.assertLessEqual(w.bar.height(), 34)
        w.bar.switch_list()
        self.assertTrue(w.bar.menu.isVisible())
        w.bar.menu.hide()
        w.tray.hide()
        w.deleteLater()

    def test_ui(self):
        w = Dashboard()
        self.assertEqual(w.tabs.count(), 6)
        w.ime.start()
        w.ime.stop()
        w.bar.popup("settings")
        w.bar.popup("language")
        w.bar.keys()
        w.bar.help()
        for p in (w.bar, w.bar.menu, w.bar.keyboard, w.bar.card):
            self.assertTrue(e.user.GetWindowLongW(e.P(int(p.winId())), -20) & 0x08000000)
            p.hide()
        w.tray.hide()
        w.deleteLater()


if __name__ == "__main__":
    unittest.main()
