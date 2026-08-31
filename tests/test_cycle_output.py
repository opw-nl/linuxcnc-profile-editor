import unittest

from profiler import Point, ProfileGenerator, ProfileParams


class TestCycleOutput(unittest.TestCase):
    def setUp(self) -> None:
        self.points = [
            Point(z=0.0, x=26.0),
            Point(z=-10.0, x=24.0),
        ]

    def test_emit_g71_uses_d_for_stock_and_i_for_doc(self) -> None:
        params = ProfileParams(cycle="G71", doc=1.5, stock_allow=0.2, retract=1.0, feed_rough=150)
        gen = ProfileGenerator(params)

        lines = gen._emit_g71(self.points, contour_sub_id=20)

        self.assertEqual(lines[0], "G71 Q20 D0.200 I1.500 R1.000 F150")
        self.assertNotIn(" X", lines[0])
        self.assertNotIn(" Z", lines[0])

    def test_emit_g72_uses_d_for_stock_and_i_for_doc(self) -> None:
        params = ProfileParams(cycle="G72", doc=0.8, stock_allow=0.15, retract=0.6, feed_rough=120)
        gen = ProfileGenerator(params)

        lines = gen._emit_g72(self.points, contour_sub_id=42)

        self.assertEqual(lines[0], "G72 Q42 D0.150 I0.800 R0.600 F120")
        self.assertNotIn(" X", lines[0])
        self.assertNotIn(" Z", lines[0])

    def test_wrapper_rough_includes_separate_g0_then_cycle(self) -> None:
        params = ProfileParams(cycle="G71", doc=1.2, stock_allow=0.25)
        gen = ProfileGenerator(params)

        gcode = gen.wrapper_rough_subprogram_gcode(self.points, contour_sub_id=99, wrapper_sub_id=1001)

        self.assertIn("    G0 X52.000", gcode)
        self.assertIn("    G0 Z2.000", gcode)
        self.assertNotIn("G0 X52.000 Z2.000", gcode)
        self.assertIn("    G71 Q99 D0.250 I1.200 R1.000 F0.2", gcode)

    def test_g71_retracts_before_g70(self) -> None:
        params = ProfileParams(cycle="G71", doc=1.5, stock_allow=0.2, retract=1.0, feed_rough=150)
        gen = ProfileGenerator(params)

        lines = gen._emit_g71(self.points, contour_sub_id=20)

        self.assertEqual(lines[0], "G71 Q20 D0.200 I1.500 R1.000 F150")
        self.assertEqual(lines[1], "G0 X52.000")
        self.assertEqual(lines[2], "G0 Z2.000")
        self.assertEqual(lines[3], "G0 X52.000")
        self.assertEqual(lines[4], "G70 Q20 F0.1")

    def test_g7_does_not_halve_cycle_words(self) -> None:
        params = ProfileParams(
            cycle="G71",
            diameter_mode=True,
            doc=2.0,
            stock_allow=0.3,
            retract=1.0,
        )
        gen = ProfileGenerator(params)
        gcode = gen.wrapper_subprogram_gcode(self.points, contour_sub_id=20, wrapper_sub_id=21)
        self.assertIn("G71 Q20 D0.300 I2.000 R1.000", gcode)
        self.assertNotIn("I1.000", gcode)
        self.assertNotIn("D0.150", gcode)

    def test_arc_bulge_increases_start_x(self) -> None:
        params = ProfileParams(stock_diam=20.0, safe_clear_x=2.0, diameter_mode=True)
        gen = ProfileGenerator(params)
        line_pts = [Point(z=0.0, x=20.0), Point(z=-20.0, x=20.0)]
        # G3 on this chord bulges past the endpoints in +X.
        arc_pts = [Point(z=0.0, x=20.0), Point(z=-20.0, x=20.0, r=-15.0)]

        self.assertAlmostEqual(gen._calculate_start_x(line_pts), 22.0)
        self.assertGreater(gen._calculate_start_x(arc_pts), 22.0)
        self.assertGreater(gen._calculate_retract_x(arc_pts), gen._calculate_start_x(line_pts))


if __name__ == "__main__":
    unittest.main()
