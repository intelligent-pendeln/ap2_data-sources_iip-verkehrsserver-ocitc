from abc import ABC, abstractmethod


class OCITParserBase(ABC):
    @abstractmethod
    def parse_current(self) -> None:
        pass

    @abstractmethod
    def parse_history(self) -> None:
        pass
