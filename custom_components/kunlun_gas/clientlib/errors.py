class KunlunGasError(Exception):
    """Base exception for client and service errors."""


class InvalidAccountError(KunlunGasError):
    """The account does not match the selected supported region."""


class ServiceError(KunlunGasError):
    """The remote service could not return usable meter data."""
