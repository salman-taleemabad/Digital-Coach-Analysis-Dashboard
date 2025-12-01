# 🔄 Comparison Module - User Guide

## Overview
The Comparison Module allows you to analyze the performance improvement of your AI model before and after fine-tuning by comparing two JSON datasets side-by-side.

## How to Use

### Step 1: Select Mode
In the sidebar, you'll see two radio button options:
- **📊 Single File Analysis** - Analyze one dataset at a time
- **🔄 Before/After Comparison** - Compare two datasets (NEW!)

Select **"🔄 Before/After Comparison"**

### Step 2: Upload Files
You'll see two file uploaders:
1. **Before Fine-tuning**: Upload your baseline/original model results (e.g., `observations (1).json`)
2. **After Fine-tuning**: Upload your improved model results (e.g., `After_Finetuning_results.json`)

### Step 3: View Comparison

## What You'll See

### 📊 Overall Comparison
Three beautiful gradient cards showing:

1. **Before Fine-tuning Card** (Pink gradient)
   - Overall accuracy percentage
   - Total matches / total comparisons
   - Number of observations

2. **Improvement Card** (Purple gradient)
   - Improvement percentage with ↑ or ↓ indicator
   - Number of additional matches
   - Color-coded: Green for positive, Red for negative

3. **After Fine-tuning Card** (Blue gradient)
   - New overall accuracy percentage
   - Total matches / total comparisons
   - Number of observations

### 📈 Section-wise Comparison
Three columns showing Section B, Section C, and Section D:
- Before → After metrics
- Improvement shown as delta
- Progress bar showing after accuracy
- Caption showing before accuracy

### 📊 Indicator-wise Comparison
Three tabs with detailed analysis:

#### Tab 1: 📈 Improvement Chart
- Grouped bar charts comparing Before vs After
- Organized by section (Section B, C, D)
- Before shown in pink, After shown in blue
- Easy visual comparison for every indicator

#### Tab 2: 📋 Comparison Table
- Complete table with all indicators
- Columns: Indicator | Section | Before (%) | After (%) | Improvement (%)
- Color-coded improvements:
  - 🟢 Green background = Positive improvement
  - 🔴 Red background = Decline
  - 🟡 Yellow background = No change
- **📥 Download button** to export comparison as CSV

#### Tab 3: 🎯 Top Changes
Two columns showing:
- **✅ Top 5 Improvements**: Indicators with biggest gains
- **⚠️ Top 5 Declines**: Indicators that decreased (if any)

Each entry shows: Indicator name, Before% → After%, Change%

### 📝 Summary
Four metric cards showing:
1. **Indicators Improved**: Count of improved indicators / total
2. **Indicators Declined**: Count of declined indicators / total
3. **Unchanged**: Count of unchanged indicators
4. **Avg Improvement**: Average improvement across all indicators

## Accuracy Calculation Method

The comparison module uses **Weighted Average** calculation:

```
Overall Accuracy = (Total Matches across all indicators) ÷ (Total Comparisons) × 100
```

This ensures each indicator comparison counts equally, regardless of which section it belongs to.

### Example:
- Before: 250 matches out of 400 total comparisons = 62.5%
- After: 280 matches out of 400 total comparisons = 70.0%
- Improvement: +7.5%

## Features

✅ Side-by-side comparison of two datasets
✅ Overall accuracy metrics with beautiful visualizations
✅ Section-wise breakdown (B, C, D)
✅ Indicator-level detailed analysis
✅ Interactive charts using Plotly
✅ Color-coded improvements/declines
✅ Top 5 improvements and declines
✅ CSV export functionality
✅ Summary statistics

## Tips for Best Results

1. **Ensure same indicators**: Both datasets should ideally have the same indicators for accurate comparison
2. **Missing data**: If an indicator exists in one dataset but not the other, it will be filled with 0% accuracy
3. **File format**: Both files must follow the same JSON structure with `human_results` and `ai_results`

## JSON Structure Required

Both before and after files should have this structure:

```json
[
  {
    "id": "unique-id",
    "human_results": {
      "section_b": {
        "scores": {
          "B1": "YES",
          "B2": "NO"
        }
      },
      "section_c": { "scores": {...} },
      "section_d": { "scores": {...} }
    },
    "ai_results": {
      "section_b": {
        "scores": {
          "B1": "PARTIAL",
          "B2": "NO"
        }
      },
      "section_c": { "scores": {...} },
      "section_d": { "scores": {...} }
    }
  }
]
```

## Support

The application is now running at:
- Local: http://localhost:8501
- Network: http://10.10.20.121:8501
- External: http://124.109.40.186:8501

You can access it from any browser and upload your JSON files to see the comparison!
