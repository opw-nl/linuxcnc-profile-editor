import unittest

from profiler import Point, ProfileGenerator, ProfileParams


class TestCycleOutput(unittest.TestCase):
    def setUp(self) -> None:
        self.points = [
            Point(z=0.0, x=26.0),
            Point(z=-10.0, x=24.0),
        ]

    def test_emit_g71_uses_d_for_doc_and_i_for_stock(self) -> None:
        params = ProfileParams(cycle="G71", doc=1.5, stock_allow=0.2, retract=1.0, feed_rough=150)
        gen = ProfileGenerator(params)

        lines = gen._emit_g71(self.points, contour_sub_id=20)

        self.assertEqual(lines[0], "G71 Q20 D1.500 I0.200 R1.000 F150")
        self.assertNotIn(" X", lines[0])
        self.assertNotIn(" Z", lines[0])

    def test_emit_g72_uses_d_for_doc_and_i_for_stock(self) -> None:
        params = ProfileParams(cycle="G72", doc=0.8, stock_allow=0.15, retract=0.6, feed_rough=120)
        gen = ProfileGenerator(params)

        lines = gen._emit_g72(self.points, contour_sub_id=42)

        self.assertEqual(lines[0], "G72 Q42 D0.800 I0.150 R0.600 F120")
        self.assertNotIn(" X", lines[0])
        self.assertNotIn(" Z", lines[0])

    def test_wrapper_rough_includes_separate_g0_then_cycle(self) -> None:
        params = ProfileParams(cycle="G71", doc=1.2, stock_allow=0.25)
        gen = ProfileGenerator(params)

        gcode = gen.wrapper_rough_subprogram_gcode(self.points, contour_sub_id=99, wrapper_sub_id=1001)

        self.assertIn("    G0 X52.000 Z2.000", gcode)
        self.assertIn("    G71 Q99 D1.200 I0.250 R1.000 F0.2", gcode)


if __name__ == "__main__":
    unittest.main()
