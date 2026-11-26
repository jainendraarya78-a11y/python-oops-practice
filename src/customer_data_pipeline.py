import os
import numpy as np
import pandas as pd


class CustomerDataPipeline:

    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None
        self.cleaned_df = None
        self.summary = {}

        self.required_columns = [
            "CustomerID",
            "Age",
            "Income",
            "Experience",
            "PurchaseAmount",
            "Purchased"
        ]

        self.numeric_columns = [
            "Age",
            "Income",
            "Experience",
            "PurchaseAmount"
        ]

    # 1. Validate File
    def validate_file(self):

        if not isinstance(self.file_path, str):
            raise TypeError("File path must be a string.")

        if not self.file_path.lower().endswith(".csv"):
            raise ValueError("Only CSV files are supported.")

        if not os.path.isfile(self.file_path):
            raise FileNotFoundError(
                f"CSV file does not exist: {self.file_path}"
            )

        print("\nFile validation successful!")

    # 2. Load Data
    def load_data(self):

        self.df = pd.read_csv(self.file_path)

        print("\nCSV file loaded successfully!")
        print(self.df.head())

    # 3. Validate Columns
    def validate_columns(self):

        missing_columns = [
            col for col in self.required_columns
            if col not in self.df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Required columns are missing: {missing_columns}"
            )

        print("\nAll required columns are available.")

    # 4. Inspect Dataset
    def inspect_dataset(self):

        print("\n" + "=" * 60)
        print("DATASET INSPECTION")
        print("=" * 60)

        print("\nDataset Shape:", self.df.shape)
        print("Total Rows:", self.df.shape[0])
        print("Total Columns:", self.df.shape[1])

        print("\nColumn Names:")
        print(self.df.columns.tolist())

        print("\nData Types:")
        print(self.df.dtypes)

        print("\nMemory Information:")
        self.df.info(memory_usage="deep")

    # 5. Generate Quality Report
    def generate_quality_report(self):

        print("\n" + "=" * 60)
        print("DATA QUALITY REPORT")
        print("=" * 60)

        total_rows = len(self.df)

        report = pd.DataFrame({
            "Data Type": self.df.dtypes.astype(str),
            "Missing Count": self.df.isnull().sum(),
            "Missing Percentage": (
                self.df.isnull().sum() / total_rows * 100
            ).round(2),
            "Unique Values": self.df.nunique()
        })

        print(report)

        return report

    # 6. Find Duplicates
    def find_duplicates(self):

        duplicates = self.df.duplicated()

        print("\nTotal Duplicate Records:", duplicates.sum())

        if duplicates.any():
            print("\nDuplicate Records:")
            print(self.df[duplicates])

        return self.df[duplicates]

    # 7. Remove Duplicates
    def remove_duplicates(self):

        self.cleaned_df = self.df.drop_duplicates().copy()

        removed = len(self.df) - len(self.cleaned_df)

        print("\nDuplicate Records Removed:", removed)
        print("Cleaned Dataset Shape:", self.cleaned_df.shape)

    # 8. Handle Missing Values
    def handle_missing_values(self):

        print("\nHandling Missing Values...")

        for column in self.numeric_columns:

            self.cleaned_df[column] = pd.to_numeric(
                self.cleaned_df[column],
                errors="coerce"
            )

            median_value = self.cleaned_df[column].median()

            if pd.isna(median_value):
                raise ValueError(
                    f"Cannot calculate median for {column}."
                )

            missing_before = self.cleaned_df[column].isnull().sum()

            self.cleaned_df[column] = (
                self.cleaned_df[column].fillna(median_value)
            )

            print(
                f"{column}: {missing_before} missing values filled "
                f"with median {median_value}"
            )

        self.cleaned_df["Purchased"] = pd.to_numeric(
            self.cleaned_df["Purchased"],
            errors="coerce"
        )

    # 9. Validate Cleaned Data
    def validate_cleaned_data(self):

        print("\nValidating Cleaned Dataset...")

        if self.cleaned_df.isnull().any().any():
            raise ValueError("Missing values still exist.")

        if self.cleaned_df.duplicated().any():
            raise ValueError("Duplicate records still exist.")

        for column in self.numeric_columns + ["Purchased"]:

            if not pd.api.types.is_numeric_dtype(
                self.cleaned_df[column]
            ):
                raise TypeError(
                    f"Incorrect data type in column: {column}"
                )

        if not self.cleaned_df["Purchased"].isin([0, 1]).all():
            raise ValueError("Invalid Purchased values detected.")

        print("Cleaned dataset validation successful!")

    # 10. Detect Invalid Values
    def detect_invalid_values(self):

        print("\n" + "=" * 60)
        print("INVALID VALUE DETECTION")
        print("=" * 60)

        invalid_conditions = {
            "Age": self.cleaned_df["Age"] <= 0,
            "Income": self.cleaned_df["Income"] < 0,
            "Experience": self.cleaned_df["Experience"] < 0,
            "PurchaseAmount": self.cleaned_df["PurchaseAmount"] < 0,
            "Purchased": ~self.cleaned_df["Purchased"].isin([0, 1])
        }

        invalid_found = False

        for column, condition in invalid_conditions.items():

            invalid_rows = self.cleaned_df[condition]

            if not invalid_rows.empty:
                invalid_found = True

                print(f"\nInvalid values in {column}:")
                print(invalid_rows[["CustomerID", column]])

        if invalid_found:
            raise ValueError(
                "Invalid dataset values detected."
            )

        print("No invalid values found!")

    # 11. Create Features
    def create_features(self):

        print("\nCreating New Features...")

        experience = self.cleaned_df["Experience"]

        self.cleaned_df["IncomePerExperience"] = np.divide(
            self.cleaned_df["Income"],
            experience,
            out=np.zeros(len(self.cleaned_df), dtype=float),
            where=experience.to_numpy() != 0
        )

        self.cleaned_df["PurchaseCategory"] = np.select(
            [
                self.cleaned_df["PurchaseAmount"] < 2000,
                self.cleaned_df["PurchaseAmount"] <= 5000
            ],
            ["Low", "Medium"],
            default="High"
        )

        print("IncomePerExperience created.")
        print("PurchaseCategory created.")

    # 12. Create Age Group
    def create_age_group(self):

        self.cleaned_df["AgeGroup"] = np.select(
            [
                self.cleaned_df["Age"] < 30,
                self.cleaned_df["Age"] <= 40
            ],
            ["Young", "Adult"],
            default="Senior"
        )

        print("\nAgeGroup feature created.")

    # 13. Get High Value Customers
    def get_high_value_customers(self):

        high_value = self.cleaned_df[
            self.cleaned_df["PurchaseAmount"] > 5000
        ]

        print("\nHigh Value Customers:")
        print(high_value)

        return high_value

    # 14. Sort By Purchase Amount
    def sort_by_purchase_amount(self):

        sorted_data = self.cleaned_df.sort_values(
            by="PurchaseAmount",
            ascending=False
        )

        print("\nCustomers Sorted By Purchase Amount:")
        print(sorted_data)

        return sorted_data

    # 15. Calculate Statistics
    def calculate_statistics(self):

        columns = [
            "Age",
            "Income",
            "Experience",
            "PurchaseAmount",
            "IncomePerExperience"
        ]

        statistics = self.cleaned_df[columns].agg(
            ["mean", "median", "min", "max", "std"]
        )

        print("\n" + "=" * 60)
        print("STATISTICAL ANALYSIS")
        print("=" * 60)

        print(statistics.round(2))

        return statistics

    # 16. Calculate Correlation
    def calculate_correlation(self):

        columns = [
            "Age",
            "Income",
            "Experience",
            "PurchaseAmount",
            "Purchased"
        ]

        correlation = self.cleaned_df[columns].corr()

        print("\n" + "=" * 60)
        print("CORRELATION ANALYSIS")
        print("=" * 60)

        print(correlation.round(2))

        print("\nCorrelation Interpretation:")

        for column in columns[:-1]:

            value = correlation.loc[column, "Purchased"]

            if value > 0.1:
                meaning = "Positive Correlation"

            elif value < -0.1:
                meaning = "Negative Correlation"

            else:
                meaning = "Near-Zero Correlation"

            print(f"{column}: {value:.2f} - {meaning}")

        print("\nCorrelation does not prove causation.")

        return correlation

    # 17. Analyze By Purchase Status
    def analyze_by_purchase_status(self):

        grouped = self.cleaned_df.groupby("Purchased").agg(
            CustomerCount=("CustomerID", "count"),
            AverageAge=("Age", "mean"),
            AverageIncome=("Income", "mean"),
            AveragePurchaseAmount=("PurchaseAmount", "mean")
        )

        print("\n" + "=" * 60)
        print("GROUPED ANALYSIS BY PURCHASE STATUS")
        print("=" * 60)

        print(grouped.round(2))

        return grouped

    # 18. Perform EDA
    def perform_eda(self):

        print("\n" + "=" * 60)
        print("EXPLORATORY DATA ANALYSIS SUMMARY")
        print("=" * 60)

        age_group = self.cleaned_df["AgeGroup"].value_counts()
        purchase_category = (
            self.cleaned_df["PurchaseCategory"].value_counts()
        )

        self.summary = {
            "Total Customers": len(self.cleaned_df),
            "Average Age": self.cleaned_df["Age"].mean(),
            "Average Income": self.cleaned_df["Income"].mean(),
            "Median Income": self.cleaned_df["Income"].median(),
            "Highest Purchase": self.cleaned_df["PurchaseAmount"].max(),
            "Average Purchase": self.cleaned_df["PurchaseAmount"].mean(),
            "Purchasers": (
                self.cleaned_df["Purchased"] == 1
            ).sum(),
            "Non-Purchasers": (
                self.cleaned_df["Purchased"] == 0
            ).sum(),
            "Most Common Age Group": age_group.idxmax(),
            "Most Common Purchase Category": purchase_category.idxmax()
        }

        for key, value in self.summary.items():

            if isinstance(value, (float, np.floating)):
                value = round(value, 2)

            print(f"{key}: {value}")

        return self.summary

    # 19. Export Clean Data
    def export_clean_data(self):

        output_directory = "output"

        os.makedirs(output_directory, exist_ok=True)

        output_path = os.path.join(
            output_directory,
            "cleaned_customer_data.csv"
        )

        self.cleaned_df.to_csv(
            output_path,
            index=False
        )

        print("\nCleaned Dataset Exported Successfully!")
        print("Output File:", output_path)

    # 20. Bonus: Generate ML Ready Data
    def generate_ml_ready_data(self):

        feature_columns = [
            "Age",
            "Income",
            "Experience",
            "PurchaseAmount",
            "IncomePerExperience"
        ]

        X = self.cleaned_df[feature_columns].copy()
        y = self.cleaned_df["Purchased"].copy()

        print("\n" + "=" * 60)
        print("MACHINE LEARNING READY DATA")
        print("=" * 60)

        print("\nFeatures (X):")
        print(X)

        print("\nTarget (y):")
        print(y)

        print("\nX Shape:", X.shape)
        print("y Shape:", y.shape)

        return X, y

    # 21. Run Complete Pipeline
    def run_pipeline(self):

        print("\n" + "=" * 60)
        print("CUSTOMER DATA CSV PIPELINE")
        print("=" * 60)

        self.validate_file()
        self.load_data()
        self.validate_columns()
        self.inspect_dataset()
        self.generate_quality_report()
        self.find_duplicates()
        self.remove_duplicates()
        self.handle_missing_values()
        self.validate_cleaned_data()
        self.detect_invalid_values()
        self.create_features()
        self.create_age_group()

        self.get_high_value_customers()
        self.sort_by_purchase_amount()
        self.calculate_statistics()
        self.perform_eda()
        self.calculate_correlation()
        self.analyze_by_purchase_status()

        self.export_clean_data()

        X, y = self.generate_ml_ready_data()

        print("\n" + "=" * 60)
        print("PIPELINE EXECUTED SUCCESSFULLY!")
        print("=" * 60)

        return self.cleaned_df


# Main Function
def main():

    file_path = "data/customer_data.csv"

    try:
        pipeline = CustomerDataPipeline(file_path)
        pipeline.run_pipeline()

    except (FileNotFoundError, TypeError, ValueError) as error:
        print("\nPipeline Error:", error)

    except Exception as error:
        print("\nUnexpected Error:", error)


if __name__ == "__main__":
    main()