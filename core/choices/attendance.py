from django.db import models

class AttendanceStatus(models.TextChoices):
    PRESENT = 'PRESENT', 'Present'
    LATE = 'LATE', 'Late'
    ABSENT = 'ABSENT', 'Absent'

class ScanOutcome(models.TextChoices):
    SUCCESS = 'SUCCESS', 'Success'
    FAILURE = 'FAILURE', 'Failure'
    WARNING = 'WARNING', 'Warning'

class CheckInMethod(models.TextChoices):
    QR = 'QR_SCAN', 'QR Scan'
    NAME = 'NAME_SEARCH', 'Name Search'
    MEMBER_ID = 'MEMBERSHIP_ID', 'Membership ID'
