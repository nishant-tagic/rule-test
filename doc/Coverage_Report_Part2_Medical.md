# MEDICAL EXPENSE COVERAGES - DETAILED ANALYSIS

## 5. OUT-PATIENT ACCIDENTAL EXPENSES

### Overview
Covers medical expenses for accident-related treatment that doesn't require hospitalization.

### Calculation Methodology
- **Rate Type**: Absolute Sum Insured
- **Premium Rates** (from office_rates_2.json):
  - ₹10,000 SI → ₹61 premium
  - ₹50,000 SI → ₹229 premium
  - ₹1,00,000 SI → ₹381 premium

### Sum Insured Options
- **Range**: ₹10,000 to ₹1,00,000
- **Selection**: User-selectable in ₹10,000 increments
- **Default**: ₹50,000

### Coverage Includes
- Doctor consultation fees
- Diagnostic tests (X-rays, blood tests)
- Medicines and medical supplies
- Physiotherapy sessions
- Follow-up treatments

### Exclusions
- Pre-existing conditions
- Dental treatment (unless due to accident)
- Cosmetic treatment
- Alternative medicine

### Claim Process
- **Documentation**: Medical bills, prescription, accident report
- **Reimbursement**: Actual expenses up to SI limit
- **Deductible**: Nil
- **Co-payment**: Nil

---

## 6. IN-PATIENT ACCIDENTAL HOSPITALIZATION EXPENSES

### Overview
Comprehensive coverage for hospitalization expenses due to accidents.

### Calculation Methodology
- **Rate Type**: Absolute Sum Insured
- **Premium Rates**:
  - ₹1,00,000 SI → ₹324 premium
  - ₹5,00,000 SI → ₹686 premium
  - ₹7,00,000 SI → ₹838 premium
  - ₹10,00,000 SI → ₹952 premium

### Sum Insured Determination
Based on AD SI ranges from coverageByAD_SI.json:
- **₹25L AD SI**: ₹1L in-patient SI
- **₹50L AD SI**: ₹1L in-patient SI
- **₹100L+ AD SI**: ₹2L+ in-patient SI
- **₹500L+ AD SI**: ₹10L in-patient SI

### Coverage Includes
- **Room & Board**: ICU, general ward charges
- **Medical Services**: Surgery, anesthesia, nursing
- **Diagnostics**: All tests, scans, pathology
- **Medicines**: Prescribed during hospitalization
- **Medical Devices**: Implants, prosthetics
- **Ambulance**: Emergency transportation

### Pre-authorization Required
- **Cashless Treatment**: Network hospitals
- **Planned Surgeries**: 48 hours advance notice
- **Emergency**: Within 24 hours of admission

### Key Features
- **Network Hospitals**: 10,000+ hospitals across India
- **Cashless Facility**: Available at network hospitals
- **24/7 Helpline**: Medical assistance and guidance
- **No Room Rent Capping**: Full coverage as per plan

---

## 7. COMA BENEFIT

### Overview
Provides lump sum benefit if insured goes into coma due to accident.

### Calculation Methodology
- **Rate Type**: Per Lakh of Sum Insured
- **Base Rate**: 7.76 per lakh (below 5 crores)
- **Risk Premium**: 4.27 per lakh

### Sum Insured Determination
- **Formula**: 10% of AD SI
- **Maximum**: ₹10,00,000
- **Example**: ₹25L AD SI → ₹2.5L Coma Benefit

### Premium Calculation
```
For ₹2.5 lakhs Coma Benefit SI:
Base Premium = 2.5 × 7.76 = ₹19.40
```

### Benefit Trigger Conditions
- **Coma Duration**: Continuous 30 days minimum
- **Medical Certification**: Neurologist confirmation required
- **Accident Relation**: Must be directly due to covered accident
- **Consciousness Level**: Glasgow Coma Scale assessment

### Payment Structure
- **Lump Sum**: Full SI paid once conditions met
- **No Installments**: Single payment benefit
- **Additional Benefits**: Continues with other coverages

### Medical Requirements
- **Daily Medical Reports**: During coma period
- **Specialist Consultation**: Neurologist/neurosurgeon
- **Hospital Records**: Complete medical documentation
- **Family Support**: Counseling services included

### Key Features
- Provides immediate financial support
- Covers extended medical care costs
- Family counseling services included
- No waiting period beyond 30 days