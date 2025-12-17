# Python Verkehrsserver OCIT-C Client

Ein Repository zum Abfragen von Verkehrsdaten des Verkehrsservers der Stadt Osnabrück. Grundsätzlich sollte dieser Code auch auf andere Verkehrsserver, die den OCIT-C Standard unterstützen, übertragbar sein.

Aktuell werden 2 Arten von abfragen unterstützt:
- Abfrage aktueller Messdaten bzw. Informationen
- Abfrage historischer Daten

Die möglichen Datenquellen können dem OCIT-C-Standard entnommen werden. Neben aktuellen Messwerten von Zählkameras und Schleifen, gibt es auch Informationen über LSA-Schaltungen und Gruppen usw. Diese müssen ggf. individuell geparsed und verarbeitet werden.
Aktuell wird ein Wegspeicerhn der Daten und CSV, SQLite und InfluxDB unterstützt.

## Allgemeine Konfiguration & Zugangsdaten

- **Verkehrsserver**: 
  - Zugangsdaten und URL in [`config/edit.credential.json`](config/edit.credential.json) eintragen
  - Datei in `credentials.json` umbennenen
- Falls eingesetzt: **InfluxDB**:
  - Zugangsdaten, URL und Konfiguration in [`config/edit.influx_credentials.json`](config/edit.influx_credentials.json) eintragen
  - Datei in `influx_credentials.json` umbennenen
- ***Weitere Konfiguration***:
  - *Einige weitere allgemeine Konfigurationen, die nicht direkt mit den Requests zusammenenhängen(z.B. die Exportdateinamen, diese bekommen aktuell den Namen `ocit_type.dateiformat` und werden im `data/`-Ordner abgelegt) und sind fest im Quellecode benannt und nicht durch Parameter anpasspar. Diese müssen daher direkt im Code angepasst werden. Zu den anpassbaren Parametern siehe die **Parameter**-Abschnitte der jeweiligen Abfragen (unten).*
## Abfrage aktueller Daten: ocit_get_current.py


#### Anfrage 
```bash
python ocit_get_current.py --ocit_type "TrafficData_detectorGroup_currentValue" --output_format "sqlite" --loop_interval 4
```

#### Parameter 
- `--ocit_type`: Endpunkt der OCIT-C Schnitstelle bzw. abzufragende Objektklasse
- `--output_format`: Art der Speicherung der Messwerte. Aktuell unterstützt werden CSV, SQLite und InfluxDB
- `--loop_interval`: (optional) Falls dieser Parameter übergeben wird, wird das Skript periodisch aufgerufen, statt einmalig. Angabe in Minuten.
-  Pfad zu einer Datei der entsprechenden OCITC-Objekt-IDs, für die historische Daten heruntergeladen werden. Format: `.txt`-Datei mit einer ID pro Zeile (z.B. [`config/ids/teu_ids.txt`](config/ids/teu_ids.txt))

## Abfrage historischer Daten: ocit_get_history.py

#### Anfrage
```bash
python ocit_get_history.py --starttime "2024-01-01 00:00:00" --endtime "2024-01-31 23:59:59" --interval 7  --ocit_type "TrafficData_detectorGroup_calculatedValue" --id_file_path "config/teu_ids.txt" --output_format "sqlite"
```
  
#### Parameter:

- `--starttime`: Beginn des historischen Intervalls im Format  YYYY-mm-dd HH:MM:SS
- `--endtime`: Beginn des historischen Intervalls im Format  YYYY-mm-dd HH:MM:SS
- `--interval`: Größe des Abfrageintervalls im Rahmen des Zeitraums (z.B. 7 Tage auf einmal. Der Verkehrsserver unterstützt maximal 30 Tage)
- `--ocit_type`: Endpunkt der OCIT-C Schnitstelle bzw. abzufragende Objektklasse
- `--id_file_path`: Pfad zu einer Datei der entsprechenden OCITC-Objekt-IDs, für die historische Daten heruntergeladen werden. Format: `.txt`-Datei mit einer ID pro Zeile (z.B. [`config/ids/teu_ids.txt`](config/ids/teu_ids.txt))
- `--output_format`: Art der Speicherung der Messwerte. Aktuell unterstützt werden CSV, SQLite und InfluxDB

Leider unterstützt der Verkehrsserver aktuell nur die Abfrage eines Objektes definiert durch eine ID über einen Zeitraum von maximal 30 Tagen. Deswegen werden die Anfragen, basiert auf der übergebenen ID-Liste und dem Zeitraum, intern gestückelt und hinterher gesammelt.

<br>

## *Erstellen neuer Endpunkt für zusätzliche OCIT-C Objekttypen (optional)*

#### Klasse erstellen

Füge eine eigene Klasse des neuen Objekttypen im Ordner `model/` hinzu.

#### Parser erstellen

Erstelle einen Parser im Ordner `parser/`, der von `ocit_parser_base.py` erbt und implementiere die Methoden für `parse_current` und `parse_history`. 
Oft kann durch die OCIT-C Eigenschaften für die beiden Optionen der gleiche Objekt-Parser-Code verwendet werden, nur mit jeweils anderen Loops (siehe z.B. TEUParser)

#### Exporter erstellen

Erstelle einen Exporter im Ordner `export/`, der von `ocit_exporter_base` und implementiere die Funktionen für die verschiedenen Typen wie gewünscht

#### Parser & Exporter registrieren

- Registriere den erstellten Parser in `parser_util.py` in `get_parser(ocit_type)`
- Registriere den erstellten Exporter in `export_util.py` in `get_exporter(ocit_type)`

So können diese durch den in den Parametern übergebenen `ocit_type` automatisch ausgewählt werden.