
document.addEventListener("DOMContentLoaded", () => {

    // DOM elements
    const predictionForm = document.getElementById("predictionForm");
    const proceedsForm = document.getElementById("proceedsForm");

    const saleDateInput = document.getElementById("saleDate");
    const estateSelect = document.getElementById("estate");
    const teaGradeSelect = document.getElementById("teaGrade");

    const predictButton = document.getElementById("predictButton");

    const predictionResult = document.getElementById("predictionResult");
    const predictedPriceElement = document.getElementById("predictedPrice");
    const modelNameElement = document.getElementById("modelName");
    const modelVersionElement = document.getElementById("modelVersion");

    const soldKilosInput = document.getElementById("soldKilos");
    const proceedsResult = document.getElementById("proceedsResult");
    const estimatedProceedsElement = document.getElementById("estimatedProceeds");

    const predictionError = document.getElementById("predictionError");
    const proceedsError = document.getElementById("proceedsError");
    const clearButton = document.getElementById("clearButton");

    // Store the prediction separately from the proceeds calculation.
    let predictedAveragePrice = null;


    // Format currency
    function formatCurrency(value) {
        return new Intl.NumberFormat("en-LK", {
            style: "currency",
            currency: "LKR",
            minimumFractionDigits: 2,
            maximumFractionDigits: 2
        }).format(value);
    }


    // Display API errors
    function getErrorMessage(data) {
        if (typeof data.detail === "string") {
            return data.detail;
        }

        if (Array.isArray(data.detail)) {
            return data.detail
                .map(error => error.msg)
                .join(", ");
        }

        return data.message || "An unexpected error occurred.";
    }


    // Load Estate and Tea Grade options
    async function loadOptions() {

        try {
            const response = await fetch("/api/options");

            const data = await response.json();

            if (!response.ok) {
                throw new Error(getErrorMessage(data));
            }

            data.estates.forEach(estate => {
                const option = document.createElement("option");

                option.value = estate;
                option.textContent = estate;

                estateSelect.appendChild(option);
            });

            data.tea_grades.forEach(grade => {
                const option = document.createElement("option");

                option.value = grade;
                option.textContent = grade;

                teaGradeSelect.appendChild(option);
            });

        } catch (error) {
            predictionError.textContent =
                "Unable to load prediction options: " + error.message;

            predictButton.disabled = true;
        }
    }


    // Handle price prediction
    predictionForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        predictionError.textContent = "";
        proceedsError.textContent = "";

        predictionResult.classList.add("hidden");
        proceedsResult.classList.add("hidden");

        predictedAveragePrice = null;

        predictButton.disabled = true;
        predictButton.textContent = "Predicting...";

        const requestData = {
            expected_sale_date: saleDateInput.value,
            estate: estateSelect.value,
            tea_grade: teaGradeSelect.value
        };

        try {

            const response = await fetch("/api/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(requestData)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(getErrorMessage(data));
            }

            if (!data.success) {
                throw new Error(
                    data.message || "Prediction could not be generated."
                );
            }

            predictedAveragePrice =
                Number(data.predicted_average_price);

            if (
                !Number.isFinite(predictedAveragePrice) ||
                predictedAveragePrice <= 0
            ) {
                throw new Error("Invalid prediction returned by the server.");
            }

            // Display prediction
            predictedPriceElement.textContent =
                formatCurrency(predictedAveragePrice);

            modelNameElement.textContent = data.model_name;
            modelVersionElement.textContent = data.model_version;

            predictionResult.classList.remove("hidden");

            // Reset quantity and previous proceeds
            proceedsForm.reset();

            // Scroll to prediction result
            predictionResult.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

        } catch (error) {

            predictionError.textContent = error.message;

        } finally {

            predictButton.disabled = false;
            predictButton.textContent = "Predict Average Price";

        }
    });


    // Handle estimated proceeds calculation
    proceedsForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        proceedsError.textContent = "";
        proceedsResult.classList.add("hidden");

        if (
            predictedAveragePrice === null ||
            !Number.isFinite(predictedAveragePrice)
        ) {
            proceedsError.textContent =
                "Please generate a price prediction first.";
            return;
        }

        const expectedSoldKilos = Number(soldKilosInput.value);

        if (
            !Number.isFinite(expectedSoldKilos) ||
            expectedSoldKilos <= 0
        ) {
            proceedsError.textContent =
                "Please enter a valid Sold Kilos value greater than zero.";
            return;
        }

        const submitButton = proceedsForm.querySelector("button");

        submitButton.disabled = true;
        submitButton.textContent = "Calculating...";

        const requestData = {
            predicted_average_price: predictedAveragePrice,
            expected_sold_kilos: expectedSoldKilos
        };

        try {

            const response = await fetch("/api/calculate-proceeds", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(requestData)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(getErrorMessage(data));
            }

            if (!data.success) {
                throw new Error(
                    data.message || "Proceeds calculation failed."
                );
            }

            estimatedProceedsElement.textContent =
                formatCurrency(Number(data.estimated_sale_proceeds));

            proceedsResult.classList.remove("hidden");

            proceedsResult.scrollIntoView({
                behavior: "smooth",
                block: "nearest"
            });

        } catch (error) {

            proceedsError.textContent = error.message;

        } finally {

            submitButton.disabled = false;
            submitButton.textContent = "Calculate Estimated Proceeds";

        }
    });


    // Clear all inputs and results
clearButton.addEventListener("click", () => {

    // Reset prediction form
    predictionForm.reset();

    // Reset proceeds form
    proceedsForm.reset();

    // Clear prediction and proceeds data
    predictedAveragePrice = null;

    // Hide result sections
    predictionResult.classList.add("hidden");
    proceedsResult.classList.add("hidden");

    // Clear error messages
    predictionError.textContent = "";
    proceedsError.textContent = "";

    // Reset displayed values
    predictedPriceElement.textContent = "LKR 0.00";
    modelNameElement.textContent = "";
    modelVersionElement.textContent = "";
    estimatedProceedsElement.textContent = "LKR 0.00";

    // Reset date field
    saleDateInput.value = "";

});

    // Initialize application
    loadOptions();

});
