from parser.ocit_parser_base import OCITParserBase
from model.detector import DetectorMeasure, DetectorMeasureData


class DetectorParser(OCITParserBase):
    def parse_current(self, ocit_data):
        return self.__parse_detector_data_list__(ocit_data)

    def parse_history(self, ocit_data):
        return self.__parse_detector_data_list__(ocit_data)

    def __parse_detector_data_list__(self, ocit_detector_data):
        #print("Parsing detector data.", ocit_detector_data)
        data_list = ocit_detector_data["dataList"]
        if not data_list:
            print("No data found in response. Skipping.")
            print("Data:", ocit_detector_data)
            return []

        data_points = data_list["ds"]
        all_detector_measures = []
        for data_point in data_points:
            detector_measures = self.__parse_detector_data__(data_point)
            all_detector_measures.extend(detector_measures)

        return all_detector_measures

    def __parse_detector_data__(self, ocit_detector_measure):
        detector_measures = []

        detector_id = ocit_detector_measure["identifier"]["ident"]
        timestamp = ocit_detector_measure["data"]["timeline"]["Timestamp"]
        cycle = (
            ocit_detector_measure["data"]["timeline"]["Cycle"]
            if "Cycle" in ocit_detector_measure["data"]["timeline"]
            else 0
        )
        detector_state = ocit_detector_measure["data"]["detectorState"]

        if (not (detector_state != "o.k." or detector_state != "substitue_value")) or (
            "value" not in ocit_detector_measure["data"]
        ):
            print("Detector state not o.k. or has no valid data for detector:", detector_id)
            print("Data:", ocit_detector_measure)

            invald_detector_measure_data = DetectorMeasureData("all", 0, 0, 0)
            detector_measures.append(
                DetectorMeasure(
                    detector_id, timestamp, cycle, detector_state, invald_detector_measure_data
                )
            )
        else:
            vehicle_measures = self.__parse_vehicle_list__(
                ocit_detector_measure["data"]["value"]
            )
            for vehicle_measure in vehicle_measures:
                detector_measures.append(
                    DetectorMeasure(detector_id, timestamp, cycle, detector_state, vehicle_measure)
                )

        return detector_measures

    def __parse_vehicle_list__(self,ocit_vehicle_list):
        vehicle_measure_list = []
        for ocit_vehicle_data in ocit_vehicle_list:
            try:
                vehicle = ocit_vehicle_data["vehicle"]
                count = (
                    ocit_vehicle_data["count"]
                    if (
                        "count" in ocit_vehicle_data
                        and ocit_vehicle_data["count"] != None
                    )
                    else 0
                )
                occ = (
                    ocit_vehicle_data["occ"]
                    if ("occ" in ocit_vehicle_data and ocit_vehicle_data["occ"] != None)
                    else 0
                )
                speed = (
                    ocit_vehicle_data["speed"]
                    if (
                        "speed" in ocit_vehicle_data
                        and ocit_vehicle_data["speed"] != None
                    )
                    else 0
                )

                vehicle_measure_list.append(DetectorMeasureData(vehicle, count, occ, speed))
            except Exception as e:
                # also check for detector state instead of just catching all exceptions
                print("Unable to pass vehicle data:", vehicle_measure_list, e)

        return vehicle_measure_list
