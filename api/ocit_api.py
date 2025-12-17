from zeep import Client
from zeep.helpers import serialize_object
from zeep.cache import SqliteCache
from zeep.transports import Transport

import util


def get_client_with_wsdl_cache(cache_path):
    cache = SqliteCache(path=cache_path, timeout=14 * 24 * 60 * 60)
    transport = Transport(cache=cache)
    return Client(util.get_credentials()["url"], transport=transport)


def check_for_error(response):
    if (
        "errorCode" in response
        and "errorText" in response
        and response["errorCode"] != 0
    ):
        print("Error: " + str(response["errorCode"]
                              ) + " - " + response["errorText"])
        return True
    return False


def ocit_inquire(ocit_config, object_type):
    client = Client(ocit_config["url"])
    data = {
        "userName": ocit_config["user"],
        "passWord": ocit_config["password"],
        "watchdog": {"clientId": "localhost", "timeOut": 120},
        "objectType": object_type,
    }
    response = client.service.inquireAll(**data)
    response_dict = serialize_object(response)

    return response_dict


def ocit_get(ocit_config, object_type, history_config, client=None):
    if client is None:
        client = Client(ocit_config["url"])

    data = {
        "userName": ocit_config["user"],
        "passWord": ocit_config["password"],
        "watchdog": {"clientId": "localhost", "timeOut": 300},
        "objectType": object_type,
        "filterList": {
            "filter": [{"identifier": {"ident": history_config["objectId"]}}]
        },
        "storetime": history_config["startTime"],
        "endStore": history_config["endTime"],
    }

    response = client.service.get(**data)
    response_dict = serialize_object(response)

    return response_dict
