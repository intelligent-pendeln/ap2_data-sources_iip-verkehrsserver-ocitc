from parser.ocit_parser_base import OCITParserBase
from model.subsection_los import SubSectionLoS


class SubSectionLoSParser(OCITParserBase):
    def parse_current(self, ocit_data):
        return self.__parse_subsection_los_data_list__(ocit_data)

    def parse_history(self, ocit_data):
        return self.__parse_subsection_los_data_list__(ocit_data)

    def __parse_subsection_los_data_list__(self, ocit_los_data_list):
        data_list = ocit_los_data_list["dataList"]
        if not data_list:
            print("No data found in response. Skipping.")
            return []

        data_points = data_list["ds"]
        all_los_measures = []
        for data_point in data_points:
            los_measure = self.__parse_los_data__(data_point)
            all_los_measures.append(los_measure)

        return all_los_measures

    def __parse_los_data__(self, ocit_los_measure):
        subsection_id = ocit_los_measure["identifier"]["ident"]
        timestamp = ocit_los_measure["data"]["timeline"]["Timestamp"]

        data = ocit_los_measure["data"]
        los = data["los"] if "los" in data and data["los"] is not None else 0
        predictedLos = data["predictedLos"] if "predictedLos" in data and data["predictedLos"] is not None else 0
        travelTime = data["travelTime"] if "travelTime" in data and data["travelTime"] is not None else 0
        normalizedTravelTime = data["normalizedTravelTime"] if "normalizedTravelTime" in data and data["normalizedTravelTime"] is not None else 0
        predictedTravelTime = data["predictedTravelTime"] if "predictedTravelTime" in data and data["predictedTravelTime"] is not None else 0

        subsection_los = SubSectionLoS(
            subsection_id, timestamp, los, predictedLos, travelTime, normalizedTravelTime, predictedTravelTime)

        return subsection_los
