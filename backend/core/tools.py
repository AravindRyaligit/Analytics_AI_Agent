import json
import pandas as pd
from services.dataset import DatasetManager
import traceback

class ToolRegistry:
    @staticmethod
    def get_dataset_schema(dataset_id: str) -> str:
        """Returns the schema of the dataset including columns, types, and shape."""
        metadata = DatasetManager.get_metadata(dataset_id)
        if not metadata:
            return "Error: Dataset not found."
        return f"Columns: {metadata['columns']}\nTypes: {metadata['dtypes']}\nRows: {metadata['rows']}\nMissing Values: {metadata['missing_values']}"

    @staticmethod
    def get_descriptive_statistics(dataset_id: str, column_name: str = None) -> str:
        """Returns descriptive statistics (mean, median, std, etc.) for a specific column or all numeric columns."""
        df = DatasetManager.get_dataframe(dataset_id)
        if df is None:
            return "Error: Dataset not found."
        
        try:
            if column_name:
                if column_name not in df.columns:
                    return f"Error: Column '{column_name}' not found in dataset."
                stats = df[column_name].describe().to_dict()
            else:
                stats = df.describe().to_dict()
            return json.dumps(stats, indent=2)
        except Exception as e:
            return f"Error computing statistics: {str(e)}"

    @staticmethod
    def group_and_aggregate(dataset_id: str, group_by_column: str, target_column: str, agg_func: str) -> str:
        """Groups the dataframe by a column and aggregates a target column (e.g. sum, mean, count)."""
        df = DatasetManager.get_dataframe(dataset_id)
        if df is None:
            return "Error: Dataset not found."
        
        try:
            valid_funcs = ['sum', 'mean', 'count', 'min', 'max', 'median']
            if agg_func not in valid_funcs:
                return f"Error: agg_func must be one of {valid_funcs}"
            
            result = df.groupby(group_by_column)[target_column].agg(agg_func).reset_index().head(50) # limit to 50 rows
            return result.to_json(orient="records")
        except Exception as e:
            return f"Error performing group and aggregate: {str(e)}"

    @staticmethod
    def filter_dataframe(dataset_id: str, filter_query: str) -> str:
        """Filters the dataframe using a pandas query string (e.g., "age > 30 and country == 'USA'"). Returns sample of results."""
        df = DatasetManager.get_dataframe(dataset_id)
        if df is None:
            return "Error: Dataset not found."
        
        try:
            filtered_df = df.query(filter_query)
            return f"Filter successful. Result shape: {filtered_df.shape}. Sample:\n{filtered_df.head(10).to_json(orient='records')}"
        except Exception as e:
            return f"Error filtering dataframe. Ensure query is a valid pandas query string. Error: {str(e)}"

    @staticmethod
    def clean_missing_values(dataset_id: str, strategy: str = "drop", fill_value: str = None) -> str:
        """Cleans missing values in the dataset. Mutates the dataset in memory."""
        df = DatasetManager.get_dataframe(dataset_id)
        if df is None:
            return "Error: Dataset not found."
        
        try:
            original_rows = len(df)
            if strategy == "drop":
                df.dropna(inplace=True)
            elif strategy == "fill":
                if fill_value is None:
                    return "Error: fill_value must be provided when strategy is 'fill'"
                df.fillna(fill_value, inplace=True)
            else:
                return f"Error: strategy must be 'drop' or 'fill'"
            
            new_rows = len(df)
            
            # Since DatasetManager doesn't expose an update method, import DATASETS
            from services.dataset import DATASETS
            DATASETS[dataset_id]['metadata']['rows'] = new_rows
            
            return f"Successfully cleaned dataset. Rows changed from {original_rows} to {new_rows}."
        except Exception as e:
            return f"Error cleaning dataset: {str(e)}"

    @staticmethod
    def generate_visualization(dataset_id: str, chart_type: str, x_column: str, y_column: str = None, filter_query: str = None) -> str:
        """
        Generates a Plotly visualization configuration.
        Returns a specific JSON payload that the frontend will interpret to render the chart.
        """
        df = DatasetManager.get_dataframe(dataset_id)
        if df is None:
            return "Error: Dataset not found."
        
        try:
            if filter_query:
                try:
                    df = df.query(filter_query)
                except Exception as e:
                    return f"Error applying filter_query: {str(e)}. Ensure query is valid pandas syntax, e.g., `ColumnName == 'Value'`"

            if not isinstance(x_column, str):
                return "Error: x_column must be the EXACT string name of the column (e.g. 'Name'), NOT a list of values."
            if y_column and not isinstance(y_column, str):
                return "Error: y_column must be the EXACT string name of the column."

            if x_column not in df.columns:
                return f"Error: Column '{x_column}' not found. Available columns are: {list(df.columns)}"
            if y_column and y_column not in df.columns:
                return f"Error: Column '{y_column}' not found."

            # We return a specially formatted string that the orchestrator will pass to the frontend
            chart_data = {
                "__is_chart": True,
                "type": chart_type,
                "x_col": x_column,
                "y_col": y_column
            }
            
            # Note: We do not serialize the whole dataframe into JSON as it might be too large.
            # Instead, we will instruct the frontend to fetch the data, or we serialize aggregated data.
            # Since this is local, we will serialize the data needed for the chart (limit 1000 rows to avoid crashing frontend).
            plot_df = df.copy()
            if len(plot_df) > 1000:
                plot_df = plot_df.sample(1000)
                
            chart_data["x_data"] = plot_df[x_column].fillna("").tolist()
            if y_column:
                chart_data["y_data"] = plot_df[y_column].fillna("").tolist()
            else:
                chart_data["y_data"] = []

            return json.dumps(chart_data)
        except Exception as e:
            return f"Error generating visualization: {str(e)}"

# A dictionary mapping tool names to their functions, used by the Agent Orchestrator
TOOLS_MAPPING = {
    "get_dataset_schema": ToolRegistry.get_dataset_schema,
    "get_descriptive_statistics": ToolRegistry.get_descriptive_statistics,
    "group_and_aggregate": ToolRegistry.group_and_aggregate,
    "filter_dataframe": ToolRegistry.filter_dataframe,
    "clean_missing_values": ToolRegistry.clean_missing_values,
    "generate_visualization": ToolRegistry.generate_visualization
}

# The tool descriptions injected into the LLM prompt
TOOLS_PROMPT_BLOCK = """
AVAILABLE TOOLS:
1. "get_dataset_schema": Returns columns, types, and missing values. Args: {"dataset_id": "id"}
2. "get_descriptive_statistics": Returns stats for a column. Args: {"dataset_id": "id", "column_name": "Exact column name"}
3. "group_and_aggregate": Groups and aggregates data. Args: {"dataset_id": "id", "group_by_column": "Exact column name", "target_column": "Exact column name", "agg_func": "sum|mean|count"}
4. "filter_dataframe": Filters rows using pandas query. Args: {"dataset_id": "id", "filter_query": "e.g. age > 30"}
5. "clean_missing_values": Drops or fills missing values. Args: {"dataset_id": "id", "strategy": "drop|fill", "fill_value": "optional"}
6. "generate_visualization": Creates a chart. Args: {"dataset_id": "id", "chart_type": "bar|line|scatter", "x_column": "Exact string name of the column for X axis", "y_column": "Exact string name of the column for Y axis", "filter_query": "Optional pandas query to filter data first, e.g. `Name == 'Aravind Ryali'`"}

CRITICAL INSTRUCTIONS - ReAct Framework:
You MUST think before you act. When you want to use a tool, you must output your reasoning first, starting with "Thought: ", followed immediately by the JSON tool call block. 

Example 1 (Visualization):
User: Generate a bar chart showing the Cost over Dates.
Agent: Thought: The user wants a bar chart. I should use the generate_visualization tool. The X-axis represents time, which is 'Date', and the Y-axis represents the metric, which is 'Cost'.
{ "tool": "generate_visualization", "args": { "chart_type": "bar", "x_column": "Date", "y_column": "Cost" } }

Example 2 (Complex Visualization with Filtering):
User: generate a bar chart for aravind with date vs cost.
Agent: Thought: The user wants a bar chart for 'aravind' specifically. The axes mentioned are 'Date' and 'Cost'. I will use the generate_visualization tool, set X-axis to 'Date' and Y-axis to 'Cost', and use the filter_query argument to only include data for Aravind (assuming the column containing names is 'Name', I'll use `Name == 'Aravind Ryali'`).
{ "tool": "generate_visualization", "args": { "chart_type": "bar", "x_column": "Date", "y_column": "Cost", "filter_query": "Name == 'Aravind Ryali'" } }

Example 3 (Statistics):
User: What is the average cost?
Agent: Thought: I need to find the average of the 'Cost' column. I will use the get_descriptive_statistics tool to get the mean.
{ "tool": "get_descriptive_statistics", "args": { "column_name": "Cost" } }

Example 3 (Final Answer):
System Tool Output: {"mean": 25.4, "max": 100, ...}
Agent: Thought: I now have the statistical data. The mean is 25.4. I will provide the final answer to the user.
The average cost in your dataset is 25.4.

IMPORTANT: When calling a tool, do not add any extra text after the JSON block.
"""
