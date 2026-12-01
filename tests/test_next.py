"""The desk hands out one damage-class task and leaves the rest of the map alone."""
import unittest

from tools.next import choose

SENS = {"id": "senescent-cells", "status": "open", "block": "senescent-cells"}
DEATH = {"id": "eu-mortality-backtest", "status": "open", "block": "measure-mortality"}
DATA = {"id": "clock-predicts", "status": "open", "work": "data", "question": "Does a clock predict deaths?"}
LAB = {"id": "muscle-stem-cells", "status": "partial", "work": "lab", "question": "Can muscle stem cells be restored?"}
CLINIC = {"id": "thymus-regrowth", "status": "partial", "work": "clinic", "question": "Can the thymus be regrown?"}
DONE = {"id": "senolysis-mice", "status": "answered", "work": "lab", "question": "Does clearing senescent cells extend life?"}


class Next(unittest.TestCase):
    def test_death_rate_tasks_are_not_handed_out(self):
        choice = choose([DEATH], [DATA, LAB, CLINIC])
        self.assertIsNone(choice["task"])
        self.assertEqual([q["id"] for q in choice["queue"]], ["clock-predicts"])

    def test_one_damage_class_task_wins_and_the_queue_is_hidden(self):
        choice = choose([DEATH, SENS], [DATA, LAB])
        self.assertEqual(choice["task"], "senescent-cells")
        self.assertEqual(choice["queue"], [])

    def test_classes_come_in_sens_order(self):
        later = {"id": "crosslinks", "status": "open", "block": "crosslinks"}
        earlier = {"id": "cell-loss", "status": "open", "block": "cell-loss"}
        choice = choose([later, earlier, DEATH], [DATA])
        self.assertEqual(choice["task"], "cell-loss")

    def test_answered_and_lab_questions_stay_off_the_queue(self):
        choice = choose([], [LAB, CLINIC, DONE, DATA])
        self.assertEqual([q["id"] for q in choice["queue"]], ["clock-predicts"])

    def test_population_death_rate_questions_are_not_a_queue(self):
        death = {"id": "mortality-forecast", "status": "partial", "work": "bench", "bench": "measure-mortality",
                 "question": "How well can future death rates be forecast?"}
        choice = choose([DEATH], [DATA, death])
        self.assertEqual([q["id"] for q in choice["queue"]], ["clock-predicts"])

    def test_an_open_task_with_the_question_id_is_not_listed_twice(self):
        task = {"id": "clock-predicts", "status": "open"}
        choice = choose([task], [DATA])
        self.assertIsNone(choice["task"])
        self.assertEqual(choice["queue"], [])


if __name__ == "__main__":
    unittest.main()
