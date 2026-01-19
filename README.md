# 🚚 Cargo Loading Optimizer  
### Fractional Knapsack Algorithm with Interactive Visualization

An interactive **Cargo Loading Optimizer** built using **Python and Gradio** that applies the **Fractional Knapsack Algorithm** to maximize profit while respecting truck capacity constraints.  
The application provides **real-time calculations, step-by-step explanations, and visual insights** for educational and practical use.

---

## 📌 Features

- 📦 Realistic cargo dataset loaded directly from GitHub
- ⚙️ Fractional Knapsack (Greedy) optimization
- 📊 Visual comparison of **Selected vs Skipped cargo**
- 🧮 Detailed step-by-step profit and capacity calculations
- 🪄 Interactive UI using **Gradio**
- 📋 Expandable cargo inventory view
- 🎯 Custom item selection and weight input
- 📈 Dynamic bar chart visualization

---

## 🧠 Algorithm Used

### Fractional Knapsack Algorithm (Greedy Approach)

1. Calculate **profit-to-weight ratio** for each item  
2. Sort items in descending order of this ratio  
3. Add items fully if capacity allows  
4. Add **fractional weight** if full item doesn’t fit  
5. Stop when capacity becomes zero  

This approach guarantees **maximum profit** for fractional cases.

---

## 🛠️ Tech Stack

- **Python**
- **Pandas** – data processing
- **NumPy** – numerical computation
- **Matplotlib** – visualization
- **Gradio** – interactive web interface

---
<img width="1346" height="591" alt="image" src="https://github.com/user-attachments/assets/67b964e4-39ad-45be-bf69-1725746a107c" />
