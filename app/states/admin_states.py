from aiogram.fsm.state import State, StatesGroup


class AddMovieStates(StatesGroup):
    waiting_content_type = State()
    waiting_video = State()
    waiting_code = State()
    waiting_title = State()
    waiting_genres = State()
    waiting_year = State()
    waiting_country = State()
    waiting_duration = State()
    waiting_language = State()
    waiting_description = State()
    waiting_poster = State()
    confirm = State()


class AddEpisodeStates(StatesGroup):
    waiting_movie_select = State()
    waiting_season = State()
    waiting_episode_number = State()
    waiting_code = State()
    waiting_video = State()


class EditMovieStates(StatesGroup):
    waiting_field_value = State()


class AddGenreStates(StatesGroup):
    waiting_name = State()


class AddChannelStates(StatesGroup):
    waiting_forward = State()


class BroadcastStates(StatesGroup):
    waiting_content_type = State()
    waiting_content = State()
    waiting_button_text = State()
    waiting_button_url = State()
    confirm = State()


class UserSearchStates(StatesGroup):
    waiting_user_id = State()


class ContactAdminStates(StatesGroup):
    waiting_message = State()
