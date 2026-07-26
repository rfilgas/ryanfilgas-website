import unittest

import components
import content


class VisibilityTests(unittest.TestCase):
    def test_hidden_pages_do_not_appear_in_navigation_or_homepage_sections(self):
        visibility = {
            "index": content.VISIBLE,
            "landscape": content.HIDDEN,
            "arial-silks": content.HOMEPAGE_HIDDEN,
        }

        header_html = components.header(visibility=visibility)
        homepage_html = components.homepage_sections(visibility=visibility)

        self.assertNotIn('href="landscape/"', header_html)
        self.assertNotIn('href="landscape/"', homepage_html)

        self.assertNotIn('href="arial-silks/"', header_html)
        self.assertNotIn('href="arial-silks/"', homepage_html)


if __name__ == "__main__":
    unittest.main()