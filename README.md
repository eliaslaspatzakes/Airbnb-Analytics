# 🏠 Airbnb NYC Analytics & Recommendation Engine

[![Streamlit](https://img.shields.io/badge/App-Streamlit-red)](https://streamlit.io/)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Status-Complete-success)]()

## 📊 Project Overview
This project is an **Interactive Data Analytics Dashboard** built to analyze the New York City Airbnb market. Unlike static reports, this application processes raw data in real-time to provide actionable insights for Hosts and Travelers.

It features a custom **"Smart Guide" Recommendation Engine** that maps user personas (e.g., *Budget Solo Traveler* vs. *Luxury Seeker*) to specific neighborhoods based on algorithmic scoring.

## 🚀 Key Features

### 1. 🧹 Automated Data Pipeline
* **Auto-Cleaning:** The app ingests raw CSVs, handles missing values, cleans currency strings (`$`, `,`), and standardizes room types automatically.
* **Logic-Based Imputation:** intelligently fills missing availability and review scores based on distribution logic.

### 2. 💰 Market Analysis (Host Perspective)
* **Pricing Strategy:** Analyzes price distributions to identify "Overpriced" listings (High Price + Low Rating).
* **Hotspot Detection:** Identifies neighborhoods with **Inelastic Demand** (High Price + Low Availability).
* **Supply Metrics:** Calculates the ratio of "Instant Bookable" homes vs. standard listings.

### 3. 🎯 Smart Recommendation Guide (User Perspective)
A built-in decision engine that filters 30,000+ listings based on:
* **Travel Persona:** (Budget, Value, Luxury).
* **Dynamic Budgeting:** Interactive price sliders.
* **Room Type Preferences:** Filters for Privacy vs. Cost.

## 🛠️ Tech Stack
* **Frontend:** Streamlit
* **Analysis:** Pandas, NumPy
* **Visualization:** Seaborn, Matplotlib
* **Data:** Airbnb Open Data (NYC)
