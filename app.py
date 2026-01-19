import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import gradio as gr
from io import BytesIO
import base64


url = "https://raw.githubusercontent.com/AatifPathan/Cargo-Loading/main/cargo_items_realistic.csv"
cargo = pd.read_csv(url)

def create_cargo_plan(capacity, *items_and_weights):
    """
    Process cargo loading plan
    capacity: truck capacity in kg
    items_and_weights: alternating item names and weights
    """
    n = len(items_and_weights) // 2

    user_items = []
    for i in range(n):
        item = items_and_weights[i*2]
        entered_weight = items_and_weights[i*2 + 1]

        if item is None or entered_weight is None or entered_weight <= 0:
            continue

        row = cargo[cargo["Item"] == item].iloc[0]
        dataset_weight = row["Weight"]
        dataset_profit = row["Profit"]
        profit = (dataset_profit / dataset_weight) * entered_weight

        user_items.append({
            "Item": item,
            "Weight": entered_weight,
            "Profit": profit,
            "Dataset Weight": dataset_weight,
            "Dataset Profit": dataset_profit
        })

    if not user_items:
        return "Please select at least one item with a valid weight.", None

    items_df = pd.DataFrame(user_items)
    items_df["Ratio"] = items_df["Profit"] / items_df["Weight"]
    items_df = items_df.sort_values(by="Ratio", ascending=False).reset_index(drop=True)

    total_profit = 0
    remaining_capacity = capacity
    selected_items = []
    skipped_items = []
    steps = []

    for i in range(len(items_df)):
        step_info = {}
        item_name = items_df.loc[i, "Item"]
        w = items_df.loc[i, "Weight"]
        p = items_df.loc[i, "Profit"]
        dataset_w = items_df.loc[i, "Dataset Weight"]
        dataset_p = items_df.loc[i, "Dataset Profit"]

        step_info["Item"] = item_name
        step_info["Entered Weight"] = w
        step_info["Dataset Weight"] = dataset_w
        step_info["Dataset Profit"] = dataset_p
        step_info["Remaining Capacity Before"] = remaining_capacity

        explanation = ""

        if remaining_capacity <= 0:
            skipped_items.append({"Item": item_name, "Weight": w})
            step_info["Action"] = "Skipped (No remaining capacity)"
            step_info["Profit Added"] = 0
            explanation += f"  Step Explanation:\n"
            explanation += f"    Remaining capacity is 0 kg.\n"
            explanation += f"    Therefore, we cannot take any weight from this item.\n"
            explanation += f"    Profit added = 0.\n"
        elif w <= remaining_capacity:
            selected_items.append({"Item": item_name, "Weight": w})
            total_profit += p
            remaining_capacity -= w
            step_info["Action"] = "Selected fully"
            step_info["Profit Added"] = p
            explanation += f"  Step Explanation:\n"
            explanation += f"    Entered weight ({w} kg) <= Remaining capacity ({remaining_capacity + w} kg)\n"
            explanation += f"    So we take the full entered weight: {w} kg.\n"
            explanation += f"    Profit calculation:\n"
            explanation += f"      Dataset Profit / Dataset Weight = {dataset_p} / {dataset_w} = {dataset_p/dataset_w:.2f} per kg\n"
            explanation += f"      Profit for entered weight = {dataset_p/dataset_w:.2f} * {w} = {p:.2f}\n"
            explanation += f"    Remaining capacity after this step = {remaining_capacity:.2f} kg\n"
        else:
            fraction = remaining_capacity / w
            selected_items.append({"Item": item_name, "Weight": remaining_capacity})
            total_profit += p * fraction
            skipped_items.append({"Item": item_name, "Weight": w - remaining_capacity})
            step_info["Action"] = f"Selected partially"
            step_info["Profit Added"] = p * fraction
            explanation += f"  Step Explanation:\n"
            explanation += f"    Entered weight ({w} kg) > Remaining capacity ({remaining_capacity} kg)\n"
            explanation += f"    Fraction of item taken = Remaining capacity / Entered weight = {remaining_capacity}/{w} = {fraction:.2f}\n"
            explanation += f"    Selected weight = Remaining capacity = {remaining_capacity:.2f} kg\n"
            explanation += f"    Skipped weight = Entered weight - Remaining capacity = {w} - {remaining_capacity} = {w - remaining_capacity:.2f} kg\n"
            explanation += f"    Profit calculation:\n"
            explanation += f"      Calculated full profit for entered weight = {p:.2f}\n"
            explanation += f"      Fractional profit = {p:.2f} * {fraction:.2f} = {p * fraction:.2f}\n"
            remaining_capacity = 0
            explanation += f"    Remaining capacity after this step = {remaining_capacity:.2f} kg\n"

        step_info["Remaining Capacity After"] = remaining_capacity
        step_info["Explanation"] = explanation
        steps.append(step_info)


    output_text = f"\n{'='*60}\n"
    output_text += "CARGO LOADING RESULTS\n"
    output_text += f"{'='*60}\n\n"

    output_text += "Selected Cargo Plan:\n"
    for item in selected_items:
        output_text += f"  • {item['Item']}: {item['Weight']:.2f} kg\n"

    output_text += "\nSkipped Cargo:\n"
    if skipped_items:
        for item in skipped_items:
            output_text += f"  • {item['Item']}: {item['Weight']:.2f} kg\n"
    else:
        output_text += "  None\n"

    output_text += f"\n{'='*60}\n"
    output_text += f"TOTAL PROFIT: ${total_profit:.2f}\n"
    output_text += f"{'='*60}\n\n"


    output_text += "\n--- Knapsack Algorithm Detailed Step-by-Step Calculation ---\n\n"
    for idx, step in enumerate(steps):
        output_text += f"Step {idx+1}: Item = {step['Item']}\n"
        output_text += f"  Dataset Weight: {step['Dataset Weight']} kg, Dataset Profit: {step['Dataset Profit']}\n"
        output_text += f"  Entered Weight: {step['Entered Weight']} kg\n"
        output_text += f"  Remaining Capacity Before Step: {step['Remaining Capacity Before']} kg\n"
        output_text += f"  Action Taken: {step['Action']}\n"
        output_text += f"  Profit Added: {step['Profit Added']:.2f}\n"
        output_text += step['Explanation']
        output_text += "\n"


    items = [item["Item"] for item in selected_items + skipped_items]
    weights_selected = [item["Weight"] for item in selected_items]
    weights_skipped = [item["Weight"] for item in skipped_items]

    max_len = max(len(weights_selected), len(weights_skipped))
    weights_selected += [0] * (max_len - len(weights_selected))
    weights_skipped += [0] * (max_len - len(weights_skipped))

    y = np.arange(max_len)

    fig, ax = plt.subplots(figsize=(10, 6))
    bar_width = 0.4
    ax.barh(y - bar_width/2, weights_selected, height=bar_width, color='green', label="Selected Cargo")
    ax.barh(y + bar_width/2, weights_skipped, height=bar_width, color='red', label="Skipped Cargo")

    item_labels = [items[i][:20] for i in range(max_len)]
    ax.set_yticks(y)
    ax.set_yticklabels(item_labels, fontsize=9)
    ax.set_xlabel("Weight (kg)")
    ax.set_title("Cargo Loading: Selected vs Skipped")
    ax.legend()
    plt.tight_layout()

    return output_text, fig

def show_cargo_inventory():
    """Return cargo inventory as formatted string"""
    return cargo[["Item", "Weight", "Profit"]].to_string(index=False)

custom_css = """
.gradio-container {
    background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%) !important;
}
"""


with gr.Blocks(css=custom_css, theme=gr.themes.Soft(), title="🚚 Cargo Loading Optimizer") as demo:
    gr.Markdown(
        """
        <h1 style="text-align: center;">🚚 Cargo Loading Optimizer</h1>
        <h3 style="text-align: center;">Optimize your truck loading with the Fractional Knapsack Algorithm</h3>
        """
    )

    with gr.Accordion("📋 View Cargo Inventory", open=False):
        cargo_display = gr.Textbox(
            value=cargo[["Item", "Weight", "Profit"]].to_string(index=False),
            lines=15,
            label="Available Cargo Items",
            interactive=False,
            show_copy_button=True
        )
        inventory_slider = gr.Slider(
            minimum=0,
            maximum=len(cargo),
            step=1,
            value=len(cargo),
            label="📊 Number of Items to Display",
            info="Slide to show fewer items from the inventory"
        )

        def update_cargo_display(num_items):
            return cargo[["Item", "Weight", "Profit"]].head(int(num_items)).to_string(index=False)

        inventory_slider.change(
            fn=update_cargo_display,
            inputs=[inventory_slider],
            outputs=[cargo_display]
        )

    with gr.Row():
        capacity_input = gr.Number(
            label="🚛 Truck Capacity (kg)",
            value=100,
            minimum=1,
            info="Enter the maximum weight your truck can carry"
        )
        num_items = gr.Slider(
            minimum=1,
            maximum=10,
            step=1,
            value=3,
            label="📦 Number of Items to Add",
            info="Select how many items you want to load"
        )

    gr.Markdown("### 📦 Select Items and Weights")

    item_components = []
    for i in range(10):
        with gr.Row(visible=(i < 3)) as row:
            item_dropdown = gr.Dropdown(
                choices=cargo["Item"].tolist(),
                label=f"Item {i+1}",
                scale=2
            )
            weight_input = gr.Number(
                label=f"Weight (kg)",
                value=0,
                minimum=0,
                scale=1
            )
            item_components.append((row, item_dropdown, weight_input))

    def update_visibility(n):
        updates = []
        for i in range(10):
            updates.append(gr.update(visible=(i < n)))
        return updates

    num_items.change(
        fn=update_visibility,
        inputs=[num_items],
        outputs=[row for row, _, _ in item_components]
    )

    calculate_btn = gr.Button("🚀 Calculate Optimal Loading Plan", variant="primary", size="lg")

    gr.Markdown("### 📊 Results")

    with gr.Row():
        with gr.Column(scale=1):
            output_text = gr.Textbox(
                label="Detailed Results",
                lines=20,
                max_lines=30
            )
        with gr.Column(scale=1):
            output_plot = gr.Plot(label="Visualization")


    def calculate_wrapper(capacity, n, *items_and_weights):
        relevant_items = []
        for i in range(int(n)):
            relevant_items.append(items_and_weights[i*2])
            relevant_items.append(items_and_weights[i*2 + 1])
        return create_cargo_plan(capacity, *relevant_items)

    all_inputs = [capacity_input, num_items]
    for _, dropdown, weight in item_components:
        all_inputs.extend([dropdown, weight])

    calculate_btn.click(
        fn=calculate_wrapper,
        inputs=all_inputs,
        outputs=[output_text, output_plot]
    )

    gr.Markdown(
        """
        ---
        ### 💡 How it works
        This tool uses the **Fractional Knapsack Algorithm** to maximize profit:
        1. Items are sorted by profit-to-weight ratio
        2. Items with highest ratio are loaded first
        3. If an item doesn't fully fit, a fraction is taken
        """
    )

if __name__ == "__main__":
    demo.launch(share=True, show_api=False)
