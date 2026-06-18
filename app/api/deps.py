from typing import Annotated

from fastapi import Depends


def get_current_user():
    return None


CurrentUser = Annotated[object | None, Depends(get_current_user)]
