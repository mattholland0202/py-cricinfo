"""Exceptions raised by the package."""

from http import HTTPStatus


class CricinfoAPIException(Exception):  # noqa: N818 - renaming would break code that catches it
    """Raised when a request to Cricinfo returns a status code other than 200."""

    status_code: int
    route: str
    content: dict | str | None = None

    def __init__(self, status_code: int, route: str, content: dict | str | None) -> None:
        self.status_code = status_code
        self.route = route
        self.content = content
        super().__init__()

    def output(self) -> dict:
        """
        Output the exception details as a dictionary.

        Returns
        -------
        dict
            A dictionary containing the route, and content.
        """
        return {
            "route": self.route,
            "content": self.content,
        }

    def __str__(self) -> str:
        """Describe the status code, route and content of the failed request."""
        return f"CricinfoAPIException: status_code={self.status_code}, route={self.route}, content={self.content}"


class CricinfoRateLimitedException(CricinfoAPIException):
    """Raised when Cricinfo rate limits a request, with HTTP status 429 (Too Many Requests)."""

    def __str__(self) -> str:
        """Describe the status code, route and content of the rate limited request."""
        return (
            f"CricinfoRateLimitedException: status_code={self.status_code}, route={self.route}, content={self.content}"
        )


class CricinfoBlockedException(CricinfoAPIException):
    """Raised when Cricinfo refuses a request, with HTTP status 403 or a bot-protection page in place of the content."""

    def __str__(self) -> str:
        """Describe the status code, route and content of the blocked request."""
        return f"CricinfoBlockedException: status_code={self.status_code}, route={self.route}, content={self.content}"


def exception_for_status(status_code: int, route: str, content: dict | str | None) -> CricinfoAPIException:
    """
    Create the exception for a failed request, using a more specific subclass when Cricinfo refused the request.

    Parameters
    ----------
    status_code : int
        The status code of the response. A bot-protection page is reported as 403.
    route : str
        The full route that was requested
    content : dict | str | None
        The content of the response

    Returns
    -------
    CricinfoAPIException
        A CricinfoRateLimitedException for 429, a CricinfoBlockedException for 403, otherwise a CricinfoAPIException
    """
    if status_code == HTTPStatus.TOO_MANY_REQUESTS:
        return CricinfoRateLimitedException(status_code=status_code, route=route, content=content)
    if status_code == HTTPStatus.FORBIDDEN:
        return CricinfoBlockedException(status_code=status_code, route=route, content=content)
    return CricinfoAPIException(status_code=status_code, route=route, content=content)
