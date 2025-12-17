from parser.ocit_parser_base import OCITParserBase
from model.intersection import IntersectionStatus


class IntersectionStatusParser(OCITParserBase):

    def parse_current(self, ocit_data):
        return self.__parse_intersection_status__data_list(ocit_data)

    def parse_history(self, ocit_data):
        return self.__parse_intersection_status__data_list(ocit_data)

    def __parse_intersection_status__data_list(self, ocit_data):
        data_list = ocit_data["dataList"]
        if not data_list:
            print("No data found in response. Skipping.")
            return []

        data_points = data_list["ds"]
        all_intersection_status = []
        for data_point in data_points:
            try:
                intersection_status = self.__parse_intersection_status_data__(
                    data_point)
                all_intersection_status.append(intersection_status)
            except Exception as e:
                print("Unable to pass status data. Skipping...", data_point, e)

        return all_intersection_status

    def __parse_intersection_status_data__(self, ocit_data):
        intersecion_id = ocit_data["identifier"]["ident"]
        data = ocit_data["data"]

        timestamp = data["time"]
        state = data["State"]
        controlMode = data["controlMode"]["_value_1"] if (
            "controlMode" in data and "_value_1" in data["controlMode"]) else 0
        intersectionOnOff = data["intersectionOnOff"]["_value_1"] if (
            "intersectionOnOff" in data and "_value_1" in data["intersectionOnOff"]) else 0
        signalProgram = data["signalProgram"]["_value_1"] if (
            "signalProgram" in data and "_value_1" in data["signalProgram"]) else 0
        ptOnOff = data["ptOnOff"]["_value_1"] if (
            "ptOnOff" in data and "_value_1" in data["ptOnOff"]) else 0
        itOnOff = data["itOnOff"]["_value_1"] if (
            "itOnOff" in data and "_value_1" in data["itOnOff"]) else 0
        taOnOff = data["taOnOff"]["_value_1"] if (
            "taOnOff" in data and "_value_1" in data["taOnOff"]) else 0
        priority = data["priority"]

        intersection_status = IntersectionStatus(
            intersecion_id,
            timestamp,
            state,
            controlMode,
            intersectionOnOff,
            signalProgram,
            ptOnOff,
            itOnOff,
            taOnOff,
            priority
        )

        return intersection_status
