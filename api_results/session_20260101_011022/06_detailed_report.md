# TATA AIG API Test Report

**Generated:** 2026-01-01 01:10:23  
**Session:** api_results/session_20260101_011022

---

## 📋 Executive Summary

| Metric | Value |
|--------|-------|
| Token Generation | ✅ Success |
| API Call | ✅ Success |
| Response Time | 0.14s |
| State Filter | Gujarat |
| Primary AGP | **A** |
| Total Matching Rules | 7 |
| Highest Rule Score | 200.0 |
| Rules with Highest Score | 3 |

---

## 📥 Request Details

### Payload Summary

| Field | Value |
|-------|-------|
| LOB | PA |
| Source | TATA-AIG |
| Business Type | New Business |
| Channel | Agency |
| Tenure | 5 years |
| Policy Start | 10/11/2025 |
| Policy End | 10/11/2026 |
| Branch | MUMBAI |

### Proposer Details

| Field | Value |
|-------|-------|
| Occupation | Accountant |
| Annual Income | ₹1,000,000 |
| Pincode | 400042 |

### Member Details

| # | Relationship | DOB | Gender | Occupation | Employment Type | Annual Income |
|---|--------------|-----|--------|------------|-----------------|---------------|
| 1 | Self | 02/01/2007 | Male | Agricultural Engineer | Salaried | ₹1,000,000 |
| 2 | Spouse | 01/01/1955 | Female | Air Traffic Controller | Self employed | ₹1,000,000 |

---

## 🎯 Occupation Mapping Results

| Type | Input Occupation | Matched Occupation | AGP 2.0 | Confidence |
|------|------------------|-------------------|---------|------------|
| proposer | Accountant | Certified Accountant | **A** | 100% |
| Self | Agricultural Engineer | Agricultural Engineer | **B** | 100% |
| Spouse | Air Traffic Controller | Air Traffic Controller | **A** | 100% |

### AGP Classification Summary

- **Primary AGP:** A
- **Risk Level:** Low

---

## 📊 SECTION 1: API Response (Actual)

**Status Code:** 200

⚠️ **No quotes returned by API**


---

## 📋 SECTION 2: Coverage Matching (Expected)

### Matching Summary

| Metric | Value |
|--------|-------|
| Total Rules Checked | 240 |
| Total Matching Rules | 7 |
| Highest Rule Score | **200.0** |
| Rules with Highest Score | 3 |


### Member Coverage Status

| Member | Age | Employment | Has Matching Rules | Rule Count | Notes |
|--------|-----|------------|-------------------|------------|-------|
| Self | 18 | Salaried | ✅ Yes | 7 | Highest score: 200.0 |
| Spouse | 71 | Self employed | ❌ No | 0 | Age 71 outside allowed ranges (e.g., 18.0-70) |


---

### 📌 Matched Rule 1: ID 11.0 (Score: 200.0)

#### Rule Criteria

| Criteria | Expected | Status |
|----------|----------|--------|
| State | Gujarat | ✅ |
| Channel | Agency | ✅ |
| Business Type | New Business | ✅ |
| Risk Class (AGP) | A | ✅ |
| Member Type | Self | ✅ |
| Occupation Type | Salaried | ✅ |
| Age Range | 18.0-70 | ✅ |
| Income Range | 250000-10000000000 | ✅ |
| Tenure Range | 1.0-5.0 | ✅ |

#### Additional Parameters

| Parameter | Value |
|-----------|-------|
| Income Multiplier (Max) | 25.0 |
| SI From | 1500000 |
| SI To | 100000000 |

#### ✅ Mandatory Coverage (4 coverages)

`PA01, PA02, PA03, PA08`

#### 📋 Optional Coverage (9 coverages)

`PA42, PA43, PA44, PA45, PA46, PA47, PA48, PA49, PA50`

---

### 📌 Matched Rule 2: ID 17.0 (Score: 200.0)

#### Rule Criteria

| Criteria | Expected | Status |
|----------|----------|--------|
| State | Gujarat | ✅ |
| Channel | Agency | ✅ |
| Business Type | New Business | ✅ |
| Risk Class (AGP) | A | ✅ |
| Member Type | Self | ✅ |
| Occupation Type | Salaried | ✅ |
| Age Range | 18.0-70 | ✅ |
| Income Range | 250000-10000000000 | ✅ |
| Tenure Range | 1.0-5.0 | ✅ |

#### Additional Parameters

| Parameter | Value |
|-----------|-------|
| Income Multiplier (Max) | 25.0 |
| SI From | 1500000 |
| SI To | 100000000 |

#### ✅ Mandatory Coverage (6 coverages)

`PA01, PA02, PA03, PA08, PA12, PA13`

#### 📋 Optional Coverage (14 coverages)

`PA04, PA10, PA11, PA34, PA28, PA42, PA43, PA44, PA45, PA46, PA47, PA48, PA49, PA50`

---

### 📌 Matched Rule 3: ID 18.0 (Score: 200.0)

#### Rule Criteria

| Criteria | Expected | Status |
|----------|----------|--------|
| State | Gujarat | ✅ |
| Channel | Agency | ✅ |
| Business Type | New Business | ✅ |
| Risk Class (AGP) | A | ✅ |
| Member Type | Self | ✅ |
| Occupation Type | Salaried | ✅ |
| Age Range | 18.0-70 | ✅ |
| Income Range | 250000-10000000000 | ✅ |
| Tenure Range | 1.0-5.0 | ✅ |

#### Additional Parameters

| Parameter | Value |
|-----------|-------|
| Income Multiplier (Max) | 25.0 |
| SI From | 1500000 |
| SI To | 100000000 |

#### ✅ Mandatory Coverage (10 coverages)

`PA01, PA02, PA03, PA08, PA12, PA13, PA09, PA15, PA16, PA14`

#### 📋 Optional Coverage (14 coverages)

`PA04, PA10, PA11, PA34, PA28, PA42, PA43, PA44, PA45, PA46, PA47, PA48, PA49, PA50`

---

### 📌 Matched Rule 4: ID 7.0 (Score: 100.0)

#### Rule Criteria

| Criteria | Expected | Status |
|----------|----------|--------|
| State | nan | ✅ |
| Channel | Agency | ✅ |
| Business Type | New Business | ✅ |
| Risk Class (AGP) | A | ✅ |
| Member Type | Self | ✅ |
| Occupation Type | Salaried | ✅ |
| Age Range | 18.0-70 | ✅ |
| Income Range | 250000-10000000000 | ✅ |
| Tenure Range | 1.0-5.0 | ✅ |

#### Additional Parameters

| Parameter | Value |
|-----------|-------|
| Income Multiplier (Max) | 25.0 |
| SI From | 1500000 |
| SI To | 10000000 |

#### ✅ Mandatory Coverage (4 coverages)

`PA01, PA02, PA03, PA08`

#### 📋 Optional Coverage (9 coverages)

`PA42, PA43, PA44, PA45, PA46, PA47, PA48, PA49, PA50`

---

### 📌 Matched Rule 5: ID 8.0 (Score: 100.0)

#### Rule Criteria

| Criteria | Expected | Status |
|----------|----------|--------|
| State | nan | ✅ |
| Channel | Agency | ✅ |
| Business Type | New Business | ✅ |
| Risk Class (AGP) | A | ✅ |
| Member Type | Self | ✅ |
| Occupation Type | Salaried | ✅ |
| Age Range | 18.0-70 | ✅ |
| Income Range | 250000-10000000000 | ✅ |
| Tenure Range | 1.0-5.0 | ✅ |

#### Additional Parameters

| Parameter | Value |
|-----------|-------|
| Income Multiplier (Max) | 25.0 |
| SI From | 1500000 |
| SI To | 100000000 |

#### ✅ Mandatory Coverage (5 coverages)

`PA01, PA02, PA03, PA08, PA12`

#### 📋 Optional Coverage (13 coverages)

`PA04, PA10, PA11, PA34, PA42, PA43, PA44, PA45, PA46, PA47, PA48, PA49, PA50`

---

### 📌 Matched Rule 6: ID 9.0 (Score: 100.0)

#### Rule Criteria

| Criteria | Expected | Status |
|----------|----------|--------|
| State | nan | ✅ |
| Channel | Agency | ✅ |
| Business Type | New Business | ✅ |
| Risk Class (AGP) | A | ✅ |
| Member Type | Self | ✅ |
| Occupation Type | Salaried | ✅ |
| Age Range | 18.0-70 | ✅ |
| Income Range | 250000-10000000000 | ✅ |
| Tenure Range | 1.0-5.0 | ✅ |

#### Additional Parameters

| Parameter | Value |
|-----------|-------|
| Income Multiplier (Max) | 25.0 |
| SI From | 1500000 |
| SI To | 100000000 |

#### ✅ Mandatory Coverage (8 coverages)

`PA01, PA02, PA03, PA07, PA08, PA12, PA13, PA40`

#### 📋 Optional Coverage (14 coverages)

`PA04, PA10, PA11, PA34, PA28, PA42, PA43, PA44, PA45, PA46, PA47, PA48, PA49, PA50`

---

### 📌 Matched Rule 7: ID 10.0 (Score: 100.0)

#### Rule Criteria

| Criteria | Expected | Status |
|----------|----------|--------|
| State | nan | ✅ |
| Channel | Agency | ✅ |
| Business Type | New Business | ✅ |
| Risk Class (AGP) | A | ✅ |
| Member Type | Self | ✅ |
| Occupation Type | Salaried | ✅ |
| Age Range | 18.0-70 | ✅ |
| Income Range | 250000-10000000000 | ✅ |
| Tenure Range | 1.0-5.0 | ✅ |

#### Additional Parameters

| Parameter | Value |
|-----------|-------|
| Income Multiplier (Max) | 25.0 |
| SI From | 1500000 |
| SI To | 100000000 |

#### ✅ Mandatory Coverage (13 coverages)

`PA01, PA02, PA03, PA07, PA08, PA12, PA13, PA09, PA15, PA16, PA40, PA14, PA33`

#### 📋 Optional Coverage (14 coverages)

`PA04, PA10, PA11, PA34, PA28, PA42, PA43, PA44, PA45, PA46, PA47, PA48, PA49, PA50`

---

## 🔍 SECTION 3: Final Comparison (Expected vs Actual)

**Total Coverages in API Response:** 0

### 📊 Comparison Summary Table

| Rule ID | Score | Member | Occupation | Mandatory (Found/Expected) | Optional (Found/Expected) | Match % |
|---------|-------|--------|------------|---------------------------|--------------------------|--------|
| 11.0 | 200.0 | Self | Salaried | 0/4 (0.0%) | 0/9 (0.0%) | 0.0% |
| 17.0 | 200.0 | Self | Salaried | 0/6 (0.0%) | 0/14 (0.0%) | 0.0% |
| 18.0 | 200.0 | Self | Salaried | 0/10 (0.0%) | 0/14 (0.0%) | 0.0% |
| 7.0 | 100.0 | Self | Salaried | 0/4 (0.0%) | 0/9 (0.0%) | 0.0% |
| 8.0 | 100.0 | Self | Salaried | 0/5 (0.0%) | 0/13 (0.0%) | 0.0% |
| 9.0 | 100.0 | Self | Salaried | 0/8 (0.0%) | 0/14 (0.0%) | 0.0% |
| 10.0 | 100.0 | Self | Salaried | 0/13 (0.0%) | 0/14 (0.0%) | 0.0% |


### Rule 11.0 (Score: 200.0) - Self / Salaried

#### Mandatory Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 4 |
| Found in Response | 0 |
| Missing | 4 |
| **Match Percentage** | **0.0%** |

**Mandatory Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA02` | ❌ | - |
| `PA03` | ❌ | - |
| `PA08` | ❌ | - |
| `PA01` | ❌ | - |


#### Optional Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 9 |
| Found in Response | 0 |
| Not in Response | 9 |
| **Match Percentage** | **0.0%** |

**Optional Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA44` | ❌ | - |
| `PA47` | ❌ | - |
| `PA48` | ❌ | - |
| `PA42` | ❌ | - |
| `PA45` | ❌ | - |
| `PA46` | ❌ | - |
| `PA50` | ❌ | - |
| `PA43` | ❌ | - |
| `PA49` | ❌ | - |


### Rule 17.0 (Score: 200.0) - Self / Salaried

#### Mandatory Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 6 |
| Found in Response | 0 |
| Missing | 6 |
| **Match Percentage** | **0.0%** |

**Mandatory Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA12` | ❌ | - |
| `PA02` | ❌ | - |
| `PA08` | ❌ | - |
| `PA03` | ❌ | - |
| `PA13` | ❌ | - |
| `PA01` | ❌ | - |


#### Optional Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 14 |
| Found in Response | 0 |
| Not in Response | 14 |
| **Match Percentage** | **0.0%** |

**Optional Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA44` | ❌ | - |
| `PA47` | ❌ | - |
| `PA34` | ❌ | - |
| `PA48` | ❌ | - |
| `PA10` | ❌ | - |
| `PA42` | ❌ | - |
| `PA45` | ❌ | - |
| `PA04` | ❌ | - |
| `PA46` | ❌ | - |
| `PA50` | ❌ | - |
| `PA11` | ❌ | - |
| `PA43` | ❌ | - |
| `PA49` | ❌ | - |
| `PA28` | ❌ | - |


### Rule 18.0 (Score: 200.0) - Self / Salaried

#### Mandatory Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 10 |
| Found in Response | 0 |
| Missing | 10 |
| **Match Percentage** | **0.0%** |

**Mandatory Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA12` | ❌ | - |
| `PA15` | ❌ | - |
| `PA16` | ❌ | - |
| `PA02` | ❌ | - |
| `PA09` | ❌ | - |
| `PA14` | ❌ | - |
| `PA08` | ❌ | - |
| `PA03` | ❌ | - |
| `PA13` | ❌ | - |
| `PA01` | ❌ | - |


#### Optional Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 14 |
| Found in Response | 0 |
| Not in Response | 14 |
| **Match Percentage** | **0.0%** |

**Optional Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA44` | ❌ | - |
| `PA47` | ❌ | - |
| `PA34` | ❌ | - |
| `PA48` | ❌ | - |
| `PA10` | ❌ | - |
| `PA42` | ❌ | - |
| `PA45` | ❌ | - |
| `PA04` | ❌ | - |
| `PA46` | ❌ | - |
| `PA50` | ❌ | - |
| `PA11` | ❌ | - |
| `PA43` | ❌ | - |
| `PA49` | ❌ | - |
| `PA28` | ❌ | - |


### Rule 7.0 (Score: 100.0) - Self / Salaried

#### Mandatory Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 4 |
| Found in Response | 0 |
| Missing | 4 |
| **Match Percentage** | **0.0%** |

**Mandatory Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA02` | ❌ | - |
| `PA03` | ❌ | - |
| `PA08` | ❌ | - |
| `PA01` | ❌ | - |


#### Optional Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 9 |
| Found in Response | 0 |
| Not in Response | 9 |
| **Match Percentage** | **0.0%** |

**Optional Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA44` | ❌ | - |
| `PA47` | ❌ | - |
| `PA48` | ❌ | - |
| `PA42` | ❌ | - |
| `PA45` | ❌ | - |
| `PA46` | ❌ | - |
| `PA50` | ❌ | - |
| `PA43` | ❌ | - |
| `PA49` | ❌ | - |


### Rule 8.0 (Score: 100.0) - Self / Salaried

#### Mandatory Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 5 |
| Found in Response | 0 |
| Missing | 5 |
| **Match Percentage** | **0.0%** |

**Mandatory Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA12` | ❌ | - |
| `PA02` | ❌ | - |
| `PA08` | ❌ | - |
| `PA03` | ❌ | - |
| `PA01` | ❌ | - |


#### Optional Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 13 |
| Found in Response | 0 |
| Not in Response | 13 |
| **Match Percentage** | **0.0%** |

**Optional Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA44` | ❌ | - |
| `PA47` | ❌ | - |
| `PA34` | ❌ | - |
| `PA48` | ❌ | - |
| `PA10` | ❌ | - |
| `PA42` | ❌ | - |
| `PA45` | ❌ | - |
| `PA04` | ❌ | - |
| `PA46` | ❌ | - |
| `PA50` | ❌ | - |
| `PA11` | ❌ | - |
| `PA43` | ❌ | - |
| `PA49` | ❌ | - |


### Rule 9.0 (Score: 100.0) - Self / Salaried

#### Mandatory Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 8 |
| Found in Response | 0 |
| Missing | 8 |
| **Match Percentage** | **0.0%** |

**Mandatory Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA12` | ❌ | - |
| `PA07` | ❌ | - |
| `PA02` | ❌ | - |
| `PA08` | ❌ | - |
| `PA40` | ❌ | - |
| `PA03` | ❌ | - |
| `PA13` | ❌ | - |
| `PA01` | ❌ | - |


#### Optional Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 14 |
| Found in Response | 0 |
| Not in Response | 14 |
| **Match Percentage** | **0.0%** |

**Optional Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA44` | ❌ | - |
| `PA47` | ❌ | - |
| `PA34` | ❌ | - |
| `PA48` | ❌ | - |
| `PA10` | ❌ | - |
| `PA42` | ❌ | - |
| `PA45` | ❌ | - |
| `PA04` | ❌ | - |
| `PA46` | ❌ | - |
| `PA50` | ❌ | - |
| `PA11` | ❌ | - |
| `PA43` | ❌ | - |
| `PA49` | ❌ | - |
| `PA28` | ❌ | - |


### Rule 10.0 (Score: 100.0) - Self / Salaried

#### Mandatory Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 13 |
| Found in Response | 0 |
| Missing | 13 |
| **Match Percentage** | **0.0%** |

**Mandatory Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA12` | ❌ | - |
| `PA07` | ❌ | - |
| `PA15` | ❌ | - |
| `PA33` | ❌ | - |
| `PA16` | ❌ | - |
| `PA02` | ❌ | - |
| `PA09` | ❌ | - |
| `PA14` | ❌ | - |
| `PA08` | ❌ | - |
| `PA40` | ❌ | - |
| `PA03` | ❌ | - |
| `PA13` | ❌ | - |
| `PA01` | ❌ | - |


#### Optional Coverage Match

| Metric | Value |
|--------|-------|
| Expected | 14 |
| Found in Response | 0 |
| Not in Response | 14 |
| **Match Percentage** | **0.0%** |

**Optional Coverage Details:**

| Code | Found | Premium (₹) |
|------|-------|-------------|
| `PA44` | ❌ | - |
| `PA47` | ❌ | - |
| `PA34` | ❌ | - |
| `PA48` | ❌ | - |
| `PA10` | ❌ | - |
| `PA42` | ❌ | - |
| `PA45` | ❌ | - |
| `PA04` | ❌ | - |
| `PA46` | ❌ | - |
| `PA50` | ❌ | - |
| `PA11` | ❌ | - |
| `PA43` | ❌ | - |
| `PA49` | ❌ | - |
| `PA28` | ❌ | - |


---

## 📁 Generated Files

| File | Description |
|------|-------------|
| `01_token_request.json` | Token generation request |
| `01_token_response.json` | Token generation response |
| `02_api_request.json` | Main API request payload |
| `02_api_response.json` | Complete API response |
| `03_occupation_mappings.json` | Occupation to AGP mappings |
| `04_coverage_matching.json` | Coverage rule matching results |
| `05_coverage_comparison.json` | Expected vs actual comparison |
| `06_detailed_report.md` | This report |

---

*Report generated by TATA AIG API Workflow System*  
*Session: api_results/session_20260101_011022*
