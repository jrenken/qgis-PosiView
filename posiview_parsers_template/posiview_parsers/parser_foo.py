'''
Created on Dec 8, 2026

@author: jrenken
'''

from datetime import datetime, timezone
from PosiView.dataprovider.dataparser.nmea import NmeaRecord
from PosiView.dataprovider.dataparser.parser import Parser


class FooParser(Parser):
    """
    Template for a custom NMEA parser
    """

    def parse(self, data):
        nmea = NmeaRecord(data)
        if nmea.valid:
            # do something
            pass
        return {}
