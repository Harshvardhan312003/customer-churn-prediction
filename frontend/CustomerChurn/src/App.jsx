import React from 'react';
import ChurnPredictionForm from './ChurnPredictionForm';
import './App.css'; 

function App() {
  return (
    <div className="App">
      <header className="App-header">
      </header>
      <main>
        <ChurnPredictionForm />
      </main>
      <footer>
        <p>&copy; 2024 Telco Churn Predictor. All rights reserved.</p>
      </footer>
    </div>
  );
}

export default App;