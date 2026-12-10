# Posiview Parsers

This is a template package for a custom data parser that is loaded by the Posiview plugin.

## Content

- one or more parser modules
- the package file `__init__.py`

### Parser module

The parser must implement the `parse(self, data)` method. It returns a dictionary that must contain keys such as `lat` and `lon`. A `NmeaRecord` object can or should be used for parsing.

**Keys interpreted by Posiview:**

| Key | Value |
| --- | --- |
| time | time of the fix as POSIX time (seconds since 1/1/1970) |
| lat | latitude in degrees |
| lon | longitude in degrees |
| heading | true heading of the vehicle in degrees |
| depth | depth below sea level in meters |
| altitude | height above ground in meters |
| course | course over ground in degrees |
| pitch | vehicle pitch in degrees |
| roll | vehicle roll in degrees |
| easting | easting in meters, related to the map CRS |
| northing | northing in meters, related to the map CRS |
| text | extra text, displayed in the label when enabled |

### Package file `__init__.py`

The file must contain a dictionary named `PARSERS`. The key is the name of the parser, as it appears in the data provider dialog. The value is the module name and the name of the parser class, separated by a colon (:).

Example:

```python
PARSERS = {'FOO': 'parser_foo:FooParser'}
```

## Installation

Copy the `posiview_parser` package to a location that is on the Python path recognized by QGIS. You can view suitable paths in the QGIS Python console using the `sys.modules` command.

or

Install with pip: `pip install . [--break-system-packages]`
