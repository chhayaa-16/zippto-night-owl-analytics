# M7 – AI Judgment Report

## Zippto Night Owl Analytics

## 1. Role of AI in the Project

AI was used as an analytical assistant and development copilot throughout the Zippto Night Owl project.

It supported:
- Understanding the business problem and analytical requirements.
- Planning data cleaning and analysis steps.
- Writing and reviewing Python, SQL and Streamlit code.
- Explaining statistical test results.
- Structuring business insights and management recommendations.
- Preparing project documentation.

AI-assisted outputs were treated as suggestions and were verified before being included in the final analysis.

## 2. Where AI Helped

### Data Preparation
AI helped plan the cleaning workflow for:
- Duplicate order records.
- Test orders.
- Inconsistent city names.
- Mixed UTC and IST timestamps.
- Refund records linked to original orders.

### Data Analysis
AI supported the development of calculations for:
- Night vs Day order performance.
- Average Order Value.
- Contribution margin.
- City-wise profitability.
- Refund rates.
- On-time delivery.
- Customer repeat behaviour.
- Experiment analysis.

### Dashboard Development
AI assisted in building the Streamlit dashboard with:
- KPI cards.
- Interactive city and time-period filters.
- Profitability charts.
- Refund and delivery performance.
- Experiment comparison.
- Executive business insights.

## 3. Human Verification and Judgment

AI-generated code and recommendations were not accepted blindly.

The following checks were performed:

1. Duplicate order IDs were checked after cleaning.
2. UTC timestamps were converted to IST and validated.
3. Refund records were matched against original orders.
4. Fixed night-store costs included all 16 night-enabled stores across 57 calendar nights, including zero-order store-nights.
5. Dashboard metrics were compared against independently calculated analysis results.
6. Experiment conversion results were checked using a statistical significance test.

The final business conclusions were based on verified calculations rather than AI-generated assumptions.

## 4. Important Analytical Judgments

### Night Profitability

The analysis found a final Night contribution loss of ₹7,51,693.05 after fixed store costs.

AI-assisted interpretation helped explain why higher operational performance does not necessarily mean higher profitability.

### Free Delivery Experiment

The conversion p-value was 0.377279, which is above the 0.05 significance threshold.

Therefore, there is insufficient statistical evidence that Free Delivery improved conversion.

The contribution per order was also lower in the Free Delivery group.

The recommendation is to avoid a universal Free Delivery rollout.

### City-level Decisions

Gurugram had the highest total Night loss, while Hyderabad had the lowest contribution per Night order.

These are different business measures and should not be confused.

## 5. Limitations of AI

AI can:
- Generate incorrect code.
- Misinterpret business definitions.
- Make unsupported assumptions.
- Produce incorrect statistical interpretations.
- Overlook data-quality problems.

For this reason, AI outputs require validation against source data, business rules and actual execution results.

AI should support analytical judgment, not replace it.

## 6. What AI Should Not Decide Independently

AI should not independently:
- Approve a business expansion.
- Decide store closures.
- Launch promotional campaigns.
- Claim statistical significance without testing.
- Make financial decisions without verified unit economics.

These decisions require human review and business context.

## 7. Final Reflection

This project demonstrates how AI can improve the speed of data analysis, coding, documentation and business communication.

However, reliable decision-making depends on clean data, correct calculations, statistical validation and human judgment.

**Final Principle: Use AI to accelerate analysis, but use verified evidence and human judgment to make business decisions.**