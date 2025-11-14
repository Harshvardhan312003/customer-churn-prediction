import React, { useState } from 'react';
import './ChurnPredictionForm.css'; // Component-specific styling

// Define the initial state for the 5 input features
// These are example defaults. Adjust as needed.
const initialFormData = {
    Contract: '0', // Stored as string to match select value types, will be parsed to int
    OnlineSecurity: '0',
    tenure: '24', // Default tenure in months
    InternetService: '1', // DSL, Fiber Optic, No
    MonthlyCharges: '70.00' // Default monthly charge
};

const ChurnPredictionForm = () => {
    const [formData, setFormData] = useState(initialFormData);
    const [predictionResult, setPredictionResult] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);

    // Handles changes for all input fields
    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prevState => ({
            ...prevState,
            [name]: value
        }));
    };

    // Handles form submission, sends data to Flask API
    const handleSubmit = async (e) => {
        e.preventDefault(); // Prevent default form submission behavior
        setIsLoading(true);
        setError(null);
        setPredictionResult(null); // Clear previous results

        // Prepare data for the API call
        // IMPORTANT: Ensure these categorical values match your LabelEncoder mapping
        const processedData = {
            Contract: parseInt(formData.Contract),
            OnlineSecurity: parseInt(formData.OnlineSecurity),
            InternetService: parseInt(formData.InternetService),
            tenure: parseFloat(formData.tenure),
            MonthlyCharges: parseFloat(formData.MonthlyCharges)
        };

        try {
            const response = await fetch('http://127.0.0.1:5000/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(processedData),
            });

            if (!response.ok) {
                // If response is not OK (e.g., 400 or 500), throw an error
                const errorData = await response.json();
                throw new Error(errorData.error || `HTTP error! Status: ${response.status}`);
            }

            const result = await response.json();
            setPredictionResult(result); // Set the prediction result

        } catch (err) {
            console.error("Prediction Error:", err);
            setError(`Prediction failed: ${err.message || "An unknown error occurred."} Please check if the backend is running.`);
        } finally {
            setIsLoading(false); // Stop loading regardless of success or failure
        }
    };

    // Render the form and the prediction results
    return (
        <div className="churn-prediction-container">
            <h1 className="title">Telco Churn Predictor 💡</h1>
            <p className="description">Enter key customer details to predict churn risk.</p>
            
            <form onSubmit={handleSubmit} className="prediction-form">
                {/* Input: Contract Type */}
                {/* // ... (previous code) ... */}

                {/* Input: Contract Type (Categorical) */}
                <div className="form-group">
                    <label htmlFor="Contract">Contract Type</label>
                    <select id="Contract" name="Contract" value={formData.Contract} onChange={handleChange} required>
                        <option value="0">Month-to-month</option>
                        <option value="1">One year</option>
                        <option value="2">Two year</option>
                    </select>
                    <small>0: Month-to-month, 1: One year, 2: Two year</small>
                </div>

                {/* Input: Online Security (Categorical) */}
                <div className="form-group">
                    <label htmlFor="OnlineSecurity">Online Security</label>
                    <select id="OnlineSecurity" name="OnlineSecurity" value={formData.OnlineSecurity} onChange={handleChange} required>
                        <option value="0">No</option>
                        <option value="1">Yes</option>
                        <option value="2">No Internet Service</option>
                    </select>
                    <small>0: No, 1: Yes, 2: No Internet Service</small>
                </div>

                {/* Input: Internet Service (Categorical) */}
                <div className="form-group">
                    <label htmlFor="InternetService">Internet Service</label>
                    <select id="InternetService" name="InternetService" value={formData.InternetService} onChange={handleChange} required>
                        <option value="0">DSL</option>
                        <option value="1">Fiber optic</option>
                        <option value="2">No Internet Service</option>
                    </select>
                    <small>0: DSL, 1: Fiber optic, 2: No Internet Service</small>
                </div>
                
                {/* Input: Tenure (Numerical) */}
                <div className="form-group">
                    <label htmlFor="tenure">Tenure (Months)</label>
                    <input 
                        type="number" 
                        id="tenure" 
                        name="tenure" 
                        value={formData.tenure} 
                        onChange={handleChange} 
                        min="0"
                        max="72"
                        required 
                    />
                    <small>Customer's total months with the company (0-72)</small>
                </div>

                {/* Input: Monthly Charges (Numerical) */}
                <div className="form-group">
                    <label htmlFor="MonthlyCharges">Monthly Charges ($)</label>
                    <input 
                        type="number" 
                        id="MonthlyCharges" 
                        name="MonthlyCharges" 
                        value={formData.MonthlyCharges} 
                        onChange={handleChange} 
                        step="0.01" 
                        min="0"
                        required 
                    />
                    <small>Current monthly bill for all services</small>
                </div>
                
                <button type="submit" className="submit-button" disabled={isLoading}>
                    {isLoading ? 'Predicting...' : 'Predict Churn'}
                </button>
{/* // ... (rest of the code) ... */}
            </form>

            {/* Display Results or Error */}
            {error && <div className="message error-message">{error}</div>}
            
            {predictionResult && (
                <div className={`message result-message ${predictionResult.prediction === 1 ? 'churn' : 'stay'}`}>
                    <h2>{predictionResult.message}</h2>
                    <p>
                        Probability of Churn: 
                        <strong>{Math.round(predictionResult.probability_churn * 100)}%</strong>
                    </p>
                    <div className="result-icon">
                        {predictionResult.prediction === 1 ? '🔴' : '🟢'}
                    </div>
                </div>
            )}
        </div>
    );
};

export default ChurnPredictionForm;