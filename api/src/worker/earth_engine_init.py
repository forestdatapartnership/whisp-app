import re
from contextlib import contextmanager
from typing import Iterator

from src.config import get_settings
from src.schemas import EarthEngineInput

EE_STANDARD_URL = "https://earthengine.googleapis.com"
EE_HIGH_VOLUME_URL = "https://earthengine-highvolume.googleapis.com"
_ACCESS_ERROR_RE = re.compile(r"not initialized|denied|invalid_grant|credentials|unauthorized|required permission|has not been used|access or connection problem", re.IGNORECASE)


class CallerEarthEngineError(Exception):
    pass


def is_access_error(exc: Exception) -> bool:
    return bool(_ACCESS_ERROR_RE.search(str(exc)))


def earth_engine_api_url(async_mode: bool) -> str:
    return EE_HIGH_VOLUME_URL if async_mode else EE_STANDARD_URL


def initialize_earth_engine(caller: EarthEngineInput, async_mode: bool) -> None:
    import ee
    from google.oauth2 import credentials, service_account

    try:
        if caller.accessToken is not None:
            ee_credentials = credentials.Credentials(caller.accessToken.get_secret_value())
        else:
            ee_credentials = service_account.Credentials.from_service_account_info(
                caller.task_payload()["serviceAccount"],
                scopes=["https://www.googleapis.com/auth/earthengine"],
            )
        ee.Initialize(
            credentials=ee_credentials,
            project=caller.project,
            url=earth_engine_api_url(async_mode),
        )
    except Exception as e:
        raise CallerEarthEngineError(f"Earth Engine rejected the credentials or project: {e}") from None


@contextmanager
def caller_earth_engine_session(caller_payload: dict, async_mode: bool) -> Iterator[None]:
    import ee

    caller = EarthEngineInput.model_validate(caller_payload)
    ee.Reset()
    try:
        initialize_earth_engine(caller, async_mode)
        yield
    finally:
        ee.Reset()


@contextmanager
def whisp_earth_engine_session() -> Iterator[None]:
    import openforis_whisp as whisp

    # No reset around it: a caller session resets Earth Engine before and after itself, and
    # initialize_ee keeps an existing session for the same key and endpoint.
    whisp.initialize_ee(str(get_settings().ee_credential_path.resolve()), use_high_vol_endpoint=True)
    yield
