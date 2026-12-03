from enum import StrEnum


class DeliveryQueueStatus(StrEnum):
    QUEUED = 'queued'
    DELIVERY_UNAVAILABLE = 'delivery-unavailable'
