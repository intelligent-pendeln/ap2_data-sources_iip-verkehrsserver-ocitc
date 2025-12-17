import xmltodict
import json


def ocit_teu_history_xml2json(response_xml):
    response_dict = xmltodict.parse(
        response_xml,
        process_namespaces=True,
        namespaces={
            "http://odg_und_partner/external/trafficdata": None,
            "http://odg_und_partner/OCIT_C": None,
            "http://schemas.xmlsoap.org/soap/envelope/": None,
            "http://www.w3.org/2001/XMLSchema-instance": None,
            "http://odg_und_partner/external/global": None,
        },
    )
    return json.loads(json.dumps(response_dict))

def ocit_teu_current_xml2json(response_xml):
    reponse_dict = xmltodict.parse(
        response_xml,
        process_namespaces=True,
        namespaces={
            "http://odg_und_partner/external/trafficdata": None,
            "http://odg_und_partner/OCIT_C": None,
            "http://schemas.xmlsoap.org/soap/envelope/": None,
            "http://www.w3.org/2001/XMLSchema-instance": None,
            "http://odg_und_partner/external/global": None,
        },
    )
    return json.loads(json.dumps(reponse_dict))
