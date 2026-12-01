from fastapi import HTTPException, status

class DatasetNotReadyException(HTTPException):
    def __init__(self, detail: str = "Reference dataset is not loaded or not ready yet."):
        super().__init__(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=detail)

class InvalidExperimentConfigException(HTTPException):
    def __init__(self, detail: str = "Invalid experiment configuration. K value must be between 2 and 8."):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

class ExperimentNotFoundException(HTTPException):
    def __init__(self, experiment_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experiment with ID '{experiment_id}' was not found."
        )

class UnauthorizedAccessException(HTTPException):
    def __init__(self, detail: str = "Access denied. Administrative credentials are required."):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)
