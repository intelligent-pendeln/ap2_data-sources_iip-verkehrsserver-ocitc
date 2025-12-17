from parser.ocit_parser_base import OCITParserBase
from model.teu_los import TEULoS


class TEULoSParser(OCITParserBase):
    def parse_current(self, ocit_data):
        return self.__parse_los_data_list__(ocit_data)

    def parse_history(self, ocit_data):
        return self.__parse_los_data_list__(ocit_data)

    def __parse_los_data_list__(self, ocit_los_data_list):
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
        teu_id = ocit_los_measure["identifier"]["ident"]

        data = ocit_los_measure["data"]
        timestamp = data["timeline"]["Timestamp"]
        cycle = data["timeline"]["Cycle"] if "Cycle" in data["timeline"] else 0

        los = data["los"]
        teu_los = TEULoS(teu_id, timestamp, cycle, los)

        return teu_los
