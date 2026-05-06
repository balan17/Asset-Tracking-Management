from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
class Company(models.Model):
    company_code = models.CharField(max_length=20, unique=True)
    company_name = models.CharField(max_length=100)
    gst_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=15, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.company_code} - {self.company_name}"
class UserMaster(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    role = models.CharField(
        max_length=30,
        choices=[
            ("ADMIN", "Admin"),
            ("USER", "User"),
            ("AUDITOR", "Auditor"),
        ],
        default="USER"
    )
    company = models.ForeignKey(Company, on_delete=models.PROTECT)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username
class AssetMaster(models.Model):
    asset_code = models.CharField(max_length=50, unique=True)
    asset_name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    purchase_date = models.DateField()
    purchase_value = models.DecimalField(max_digits=12, decimal_places=2)   
    rfid = models.CharField(max_length=100, unique=True,null=True,blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('issued', 'Issued'),
        ('maintenance', 'Maintenance'),
        ('scrapped', 'Scrapped'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')

    def __str__(self):
        return f"{self.asset_code} - {self.asset_name}"
class FinancialYear(models.Model):
    financial_year = models.CharField(max_length=9,unique=True)  # 2026-2027
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    audit_completed = models.BooleanField(default=False)
    audit_completed_date = models.DateField(null=True, blank=True)
    def __str__(self):
        return self.financial_year
class GroupingMaster(models.Model):
    group_name = models.CharField(max_length=100, unique=True)
    assets = models.ManyToManyField(AssetMaster)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    financial_year = models.ForeignKey(FinancialYear,on_delete=models.CASCADE,null=True,blank=True)
    def __str__(self):
        return self.group_name
class DepreciationMaster(models.Model):
    group = models.ForeignKey(
        GroupingMaster,
        on_delete=models.CASCADE
    )
    total_value = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    depreciation_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )
    depreciation_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    net_value = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )
    created_at = models.DateTimeField(auto_now_add=True)
    financial_year = models.ForeignKey(FinancialYear,on_delete=models.CASCADE,null=True,blank=True)
    def __str__(self):
        return f"{self.group.group_name} - {self.depreciation_percent}%"
class EmployeeMaster(models.Model):
    emp_code = models.CharField(max_length=20, unique=True)
    emp_name = models.CharField(max_length=100)
    designation = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    mobile = models.CharField(max_length=15, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.emp_code} - {self.emp_name}"
class Location(models.Model):
    location_code = models.CharField(max_length=20, unique=True)
    location_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.location_code} - {self.location_name}"

class MaintenanceSchedule(models.Model):

    asset = models.ForeignKey(
        "AssetMaster",
        on_delete=models.CASCADE
    )

    activity_name = models.CharField(max_length=200)

    frequency = models.CharField(
        max_length=20,
        choices=[
            ("Monthly","Monthly"),
            ("Quarterly","Quarterly"),
            ("Half Yearly","Half Yearly"),
            ("Yearly","Yearly")
        ]
    )

    last_done_date = models.DateField(null=True, blank=True)

    next_due_date = models.DateField()

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.asset.asset_name} - {self.activity_name}"
class MaintenanceActivity(models.Model):

    schedule = models.ForeignKey(
        MaintenanceSchedule,
        on_delete=models.CASCADE
    )

    asset = models.ForeignKey(
        "AssetMaster",
        on_delete=models.CASCADE
    )

    activity_date = models.DateField()

    technician = models.ForeignKey(
        "EmployeeMaster",
        on_delete=models.SET_NULL,
        null=True
    )

    remarks = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ("Completed","Completed"),
            ("Pending","Pending")
        ],
        default="Completed"
    )

    created_at = models.DateTimeField(auto_now_add=True)
class AssetIssue(models.Model):

    ASSET_TYPE_CHOICES = (
        ("movable", "Movable"),
        ("non_movable", "Non-Movable"),
    )

    ISSUE_STATUS = (
        ("issued", "Issued"),
        ("returned", "Returned"),
        ('transferred', 'Transferred'),
    )

    asset = models.ForeignKey("AssetMaster", on_delete=models.CASCADE)
    employee = models.ForeignKey("EmployeeMaster", on_delete=models.SET_NULL, null=True, blank=True)
    location = models.ForeignKey("Location", on_delete=models.SET_NULL, null=True, blank=True)

    asset_type = models.CharField(max_length=20, choices=ASSET_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=ISSUE_STATUS, default="issued")

    issued_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.asset} - {self.status}"
class RFIDTagMapping(models.Model):
    ASSET_TYPE_CHOICES = (
        ("movable", "Movable"),
        ("non_movable", "Non-Movable"),
    )
    STATUS_CHOICES = (
        ("mapped", "Mapped"),
        ("unmapped", "Unmapped"),
    )
    asset = models.ForeignKey("AssetMaster", on_delete=models.CASCADE)
    employee = models.ForeignKey("EmployeeMaster", on_delete=models.SET_NULL, null=True, blank=True)
    location = models.ForeignKey("Location", on_delete=models.SET_NULL, null=True, blank=True)

    asset_type = models.CharField(max_length=20, choices=ASSET_TYPE_CHOICES)

    rfid_tag = models.CharField(max_length=100, unique=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="mapped")

    mapped_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.rfid_tag} - {self.asset}"
class AssetReturn(models.Model):

    CONDITION_CHOICES = (
        ("good", "Good"),
        ("damaged", "Damaged"),
        ("repair", "Needs Repair"),
    )

    asset_issue = models.ForeignKey("AssetIssue", on_delete=models.CASCADE)
    asset = models.ForeignKey("AssetMaster", on_delete=models.CASCADE)

    returned_to = models.CharField(max_length=100, blank=True, null=True)  # Store Incharge
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES)

    remarks = models.TextField(blank=True, null=True)

    returned_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.asset} Returned"
class AssetAudit(models.Model):
    asset = models.ForeignKey(AssetMaster, on_delete=models.CASCADE)
    audit_status = models.CharField(max_length=20)  # Present / Missing
    condition = models.CharField(max_length=20)  # Good / Damaged
    remarks = models.TextField(blank=True, null=True)
    audited_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.asset.asset_code} - {self.audit_status}"
class AssetTransfer(models.Model):
    asset = models.ForeignKey(AssetMaster, on_delete=models.CASCADE)

    from_employee = models.ForeignKey(
        EmployeeMaster,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transfer_from_employee"
    )

    to_employee = models.ForeignKey(
        EmployeeMaster,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transfer_to_employee"
    )

    from_location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transfer_from_location"
    )

    to_location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="transfer_to_location"
    )

    transferred_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.asset.asset_code} Transfer"
class AssetScrap(models.Model):
    asset = models.ForeignKey(AssetMaster, on_delete=models.CASCADE)

    scrap_reason = models.TextField()
    scrap_date = models.DateField(auto_now_add=True)

    scrapped_by = models.ForeignKey(
        EmployeeMaster,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    def __str__(self):
        return f"{self.asset.asset_code} - Scrapped"

class TransactionMaster(models.Model):
    employee = models.ForeignKey('EmployeeMaster', on_delete=models.CASCADE)
    asset = models.ForeignKey('AssetMaster', on_delete=models.CASCADE)  # product = asset
    location = models.ForeignKey('Location', on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.emp_name} - {self.asset.asset_name}"
class AuditRecord(models.Model):
    employee = models.CharField(max_length=100)
    product = models.CharField(max_length=100)
    rfid = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=200, blank=True)