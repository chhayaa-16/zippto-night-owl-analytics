
# M1 — Data Quality Audit
## Zippto Night Owl Analysis

### 1. Raw Dataset
- Original order rows: 340,249
- Duplicate order rows removed: 3,702
- Exact duplicate rows removed: 1,133
- Test orders excluded: 900

### 2. Data Cleaning Validation
- Remaining duplicate order IDs: 0
- Remaining test orders: 0
- Clean delivered orders: 316,981
- Delivered orders since launch (28 Sep 2026): 173,726

### 3. Timestamp Validation
- UTC timestamp rows: 102,224
- UTC timestamps converted to Asia/Kolkata: 102,224
- Missing normalized timestamps: 0

### 4. Refund Validation
- Unmatched refund records: 0
- Refund records successfully linked to original delivered orders.

### 5. Conclusion
The dataset passed the final data quality audit.
Duplicate records and test orders were excluded.
City names were standardized.
Mixed UTC and IST timestamps were normalized to Asia/Kolkata.
Refund records were successfully linked to their original orders.

The cleaned dataset is suitable for the Night Owl unit economics
and business performance analysis.
