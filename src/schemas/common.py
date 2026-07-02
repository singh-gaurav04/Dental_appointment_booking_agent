from enum import Enum

#===========service type enum===========
class ServiceType(str, Enum):
    CLEANING = "Dental Cleaning"
    ROOT_CANAL = "Root Canal"
    BRACES = "Braces"
    WHITENING = "Teeth Whitening"

#===========booking status enum===========
class BookingStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"