from abc import ABC, abstractmethod


class OCITExporterBase(ABC):

    def __init__(self, ocit_type):
        self.ocit_type = ocit_type

    @abstractmethod
    def export_csv(self) -> None:
        pass

    @abstractmethod
    def export_sqlite(self) -> None:
        pass

    @abstractmethod
    def export_influx(self) -> None:
        pass
