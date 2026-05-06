================================================================================
                     ASSET TRACKING SYSTEM — RFID Asset Management
================================================================================
PROJECT OVERVIEW
----------------
A full-stack RFID-based Asset Management System built with:
  - Backend  : Python / Django (Web + REST API)
  - Database : MySQL (asset_management schema)
  - Frontend : Django HTML Templates (Web Dashboard)
  - Mobile   : Android Java App (RFID Scanner)

================================================================================
SYSTEM WORKFLOW
================================================================================

STEP 1 — SETUP MASTERS (Django Web Dashboard)
----------------------------------------------
All master data is entered FIRST through the web dashboard before scanning begins.

  1.1  Company Master
       → Enter company name, address, contact details.
       → This is the root entity for the system.

  1.2  User Master
       → Create login users for the web dashboard.

  1.3  Employee Master
       → Add employees who will be assigned assets.
       → Fields: Employee Name, Employee ID, Department, etc.
       → Each employee can be assigned one or more assets.

  1.4  Location Master
       → Add physical locations (e.g., Warehouse, Quality Dept, FCO, Dispatch).
       → These locations appear in the Android scanner dropdown.
       → The Android app fetches this list via API.

  1.5  Asset Master
       → Add all assets (products) with their RFID tag numbers.
       → Fields: Asset Name, RFID (24-char EPC hex), Category, etc.
       → RFID field must match exactly what the scanner reads.

  1.6  Transaction Master (Manual Assignment)
       → Assign an Asset to an Employee at a Location.
       → This is the "ground truth" — what is assigned where.
       → Example: Laptop → Anjali → Warehouse
       → Only manual web assignment happens here.
       → Android scanning does NOT create transactions here.

================================================================================

STEP 2 — API LAYER (Django REST APIs)
--------------------------------------
Django exposes REST APIs consumed by the Android app.

  ENDPOINT                  METHOD   PURPOSE
  ─────────────────────────────────────────────────────────────────────────
  /api/locations/           GET      Returns all locations for scanner dropdown
  /api/verify_rfid/         POST     Main scan API — compares & saves audit log
  /api/transaction/         POST     Web Transaction Master form save
  /api/audit_list/          GET      Returns audit log records (optional date filter)
  ─────────────────────────────────────────────────────────────────────────

  HOW /api/verify_rfid/ WORKS:
  ─────────────────────────────
  Android sends:
    { "rfid": "E20047120A40602309E60114", "location": "Warehouse" }

  Django checks in this order:

    1. Does this RFID exist in Asset Master?
          NO  → return { status: "notfound" }
               → No audit record saved (unknown tag)

    2. Does this asset have a Transaction (assignment)?
          NO  → return { status: "notassigned" }
               → Audit saved: "Not Assigned — No transaction found"

    3. Does the scanned location match the assigned location?
          YES → return { status: "ok" }
               → Audit saved: "Assigned in same location (Warehouse)"
          NO  → return { status: "assigned_other" }
               → Audit saved: "Assigned in Warehouse — Scanned at Quality Dept"

================================================================================

STEP 3 — ANDROID SCANNER APP (Java)
-------------------------------------
The Android app is used by staff on the floor with an RFID scanner device.

  APP FLOW:
  ─────────
  1. App opens → fetches location list from /api/locations/
  2. Staff selects their CURRENT scan location from dropdown
     (e.g., they are physically standing in "Warehouse")
  3. Staff scans RFID tags using the hardware scanner
     → Multiple tags can be scanned at once (bulk scan)
     → Each 24-char EPC tag is extracted automatically
  4. Staff taps "PROCESS SCAN"
  5. For each tag, app calls /api/verify_rfid/ with:
       - rfid = the scanned EPC
       - location = the location selected in dropdown
  6. Result is shown in the Scanned Results list:
       ✅ "Assigned in same location (Warehouse)"
       ⚠️ "Assigned in Warehouse — Scanned at Quality Dept"
       🔴 "Not Assigned — No transaction found"
       ❌ "Asset Not Found"
  7. Django automatically saves all results to the Audit Log DB table.

  NOTE: Android does NOT save audit records itself.
        /api/verify_rfid/ handles ALL saving on the server side.
        This prevents duplicate entries.

================================================================================

STEP 4 — AUDIT REPORT (Django Web Dashboard)
----------------------------------------------
  → Navigate to: Audit Log page in the web dashboard
  → Shows: Employee | Asset | RFID | Location | Timestamp | Status
  → Filter by date range (From Date → To Date) using dd-mm-yyyy format
  → Status column shows the full meaningful message saved by the API

  STATUS MESSAGES IN AUDIT LOG:
  ───────────────────────────────
  "Assigned in same location (Warehouse)"
      → Asset scanned at its correct assigned location. All good.

  "Assigned in Warehouse — Scanned at Quality Dept"
      → Asset found but physically in the wrong location.

  "Not Assigned — No transaction found"
      → Asset exists in Asset Master but not assigned to any
        employee or location in Transaction Master.

  "Asset Not Found"
      → RFID tag is completely unknown — not in Asset Master.
        No audit record is saved for this case.

================================================================================
DATABASE TABLES
================================================================================

  TABLE                  PURPOSE
  ─────────────────────────────────────────────────────────────────────────
  core_company           Company details
  core_employeemaster    Employee records
  core_location          Location master list
  core_assetmaster       Asset + RFID mapping
  core_transactionmaster Asset ↔ Employee ↔ Location assignments
  core_auditrecord       Scan audit log (employee, product, rfid,
                           location, timestamp, status)
  ─────────────────────────────────────────────────────────────────────────

  core_auditrecord columns:
    id          → Auto primary key
    employee    → Employee name (from transaction)
    product     → Asset name
    rfid        → Scanned RFID tag
    location    → Assigned location
    timestamp   → Auto set at time of scan
    status      → Detailed status message

================================================================================
QUICK SETUP CHECKLIST
================================================================================

  Django Server:
  [ ] python manage.py makemigrations
  [ ] python manage.py migrate
  [ ] python manage.py runserver 0.0.0.0:8000

  Android App:
  [ ] Update baseUrl in MainActivity.java to your server IP
        String baseUrl = "http://192.168.1.43:8000";
  [ ] Ensure Android device and server are on the same WiFi network
  [ ] Build and install APK on scanner device

  Before First Scan:
  [ ] Add Company
  [ ] Add Locations
  [ ] Add Employees
  [ ] Add Assets with correct RFID tags
  [ ] Create Transactions (assign assets to employees + locations)
  [ ] Open Android app → select location → scan

================================================================================
FILE STRUCTURE (Android App)
================================================================================

  app/src/main/
  ├── java/com/example/asset_tracking/
  │   ├── MainActivity.java       → Main scan screen + API calls
  │   ├── ScanAdapter.java        → RecyclerView adapter for scan results
  │   └── ScanItem.java           → Data model for each scan result
  ├── res/
  │   ├── layout/
  │   │   └── activity_main.xml   → Main screen layout
  │   ├── drawable/
  │   │   ├── rounded_input.xml   → EditText rounded border
  │   │   ├── spinner_border.xml  → Spinner bordered container
  │   │   └── ic_dropdown_arrow.xml → Dropdown triangle icon
  │   └── values/
  │       ├── themes.xml          → NoActionBar theme (removes top purple bar)
  │       └── colors.xml          → App color definitions

================================================================================
IMPORTANT NOTES
================================================================================

  1. RFID format: All RFID tags must be 24-character EPC hex strings.
     Example: E20047120A40602309E60114

  2. Location names must match EXACTLY between:
     - Location Master (Django)
     - Transaction Master assignment
     - Scanner dropdown selection

  3. Transaction Master is manual-only (web dashboard).
     Scanning never creates or modifies transactions.

  4. Date filter in Audit Report expects dd-mm-yyyy format
     matching the date picker in the web template.

================================================================================
                         END OF README
================================================================================