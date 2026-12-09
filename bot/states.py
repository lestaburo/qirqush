from aiogram.fsm.state import State, StatesGroup


class CityForm(StatesGroup):
    waiting_for_city = State()


class TimeForm(StatesGroup):
    waiting_for_time = State()


class BugForm(StatesGroup):
    waiting_for_bug = State()
