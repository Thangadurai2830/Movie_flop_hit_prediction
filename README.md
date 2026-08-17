# 🎬 Movie Prediction System

A Django-powered web application that uses machine learning to predict movie success based on genre, budget, and other factors.

## ✨ Features

- **🤖 ML-Powered Predictions**: Uses scikit-learn logistic regression model (68% accuracy)
- **👤 User Authentication**: Complete registration, login, and profile management
- **📊 Comprehensive Forms**: Enhanced movie input with validation and styling
- **📱 Responsive Design**: Bootstrap-powered responsive interface
- **📈 Result Analytics**: Detailed prediction results with confidence levels
- **🔒 Secure Access**: Login-protected prediction features
- **⚡ Real-time Processing**: Instant prediction results

## 🚀 Quick Start

### 1. Setup and Installation

```bash
# Navigate to project directory
cd "c:\Users\l\OneDrive\Desktop\Movie cluster"

# Run the setup script (creates test user and sample data)
python setup_system.py

# Start the server
python manage.py runserver 8001
```

### 2. Access the Application

- **Homepage**: http://127.0.0.1:8001/
- **Login**: http://127.0.0.1:8001/users/login/
- **Register**: http://127.0.0.1:8001/users/register/
- **Predict Movies**: http://127.0.0.1:8001/predict/

### 3. Test Credentials

- **Username**: `testuser`
- **Password**: `testpass123`

## 🎯 How to Predict Movies

### Step 1: Login or Register

1. Go to http://127.0.0.1:8001/users/register/ (for new users)
2. Or login at http://127.0.0.1:8001/users/login/

### Step 2: Access Prediction Form

1. Navigate to http://127.0.0.1:8001/predict/
2. Or click "Predict Movie Success" from the homepage

### Step 3: Fill Movie Details

- **Movie Title**: Enter 2-100 characters (e.g., "The Great Adventure")
- **Genre**: Select from 18 options (Action, Comedy, Horror, etc.)
- **Budget**: Enter in millions USD (e.g., "50" for $50 million)
- **Description**: Optional plot summary

### Step 4: Get Results

- Click "Predict Success"
- View prediction percentage and classification
- See confidence levels and recommendations

## 📋 Prediction Examples

### High-Budget Action Movie

```
Title: "Super Hero Returns"
Genre: Action
Budget: 200
Result: ~75% success probability
```

### Low-Budget Horror

```
Title: "Midnight Terror"
Genre: Horror
Budget: 5
Result: ~45% success probability
```

### Family Animation

```
Title: "Magic Kingdom"
Genre: Animation
Budget: 80
Result: ~65% success probability
```

- **Algorithm**: Logistic Regression
- **Training Data**: 1000 synthetic movie samples with realistic patterns
- **Features Used**:
  - Budget (in millions)
  - Genre (Action, Comedy, Drama, Horror, Romance, Sci-Fi, Thriller, Adventure)
  - Director popularity
  - Release month (seasonal impact)
  - Cast popularity score (1-10)

### 🎯 Prediction Accuracy

- Current model accuracy: **68%**
- The model considers industry patterns like:
  - Higher budgets generally increase success probability
  - Action/Adventure/Sci-Fi genres perform better
  - Summer and December releases have higher success rates
  - Established directors and popular cast increase success chances

### 🌐 Web Application Features

- **User Authentication**: Registration, login, logout
- **Movie Management**: Add new movies with detailed information
- **Prediction System**: Real-time ML predictions for movie success
- **Dashboard**: Statistics overview and recent predictions
- **Admin Interface**: Model training and management

## How It Works

### 1. Input Movie Data

Users can input:

- Movie name
- Release date
- Genre
- Director
- Cast members
- Budget
- Description
- Movie poster (optional)

### 2. Feature Extraction

The system automatically extracts ML features:

- Converts budget string to numeric value
- Extracts release month from date
- Calculates cast popularity based on number of main actors
- Maps genre and director to model categories

### 3. Prediction Generation

- Features are preprocessed (scaled and encoded)
- Logistic regression model predicts success probability
- Results include:
  - Status: "Success" or "Flop"
  - Confidence percentage
  - Detailed probability score

### 4. Results Display

- Predictions are saved to database
- Users can view detailed results
- Historical predictions are accessible

## Technical Architecture

### Backend

- **Framework**: Django 5.2.4
- **Database**: SQLite (easily configurable for MySQL/PostgreSQL)
- **ML Libraries**: scikit-learn, pandas, numpy, joblib

### Frontend

- **Templates**: Django templates with Bootstrap styling
- **CSS**: Custom responsive design
- **Icons**: Font Awesome

### Models

1. **Movie**: Stores movie information
2. **Prediction**: Stores prediction results linked to movies and users
3. **CustomUser**: Extended user model for future enhancements

## Usage Instructions

### Setup and Installation

1. Install dependencies: `pip install -r requirements.txt`
2. Run migrations: `python manage.py migrate`
3. Train ML model: `python manage.py train_model`
4. Create sample data: `python manage.py create_sample_data`
5. Start server: `python manage.py runserver`

### Using the Prediction System

1. Register/Login to the system
2. Navigate to "Predict Now"
3. Fill in movie details
4. Submit form to get prediction
5. View results with confidence scores

### Admin Features

- Access admin panel at `/admin/`
- Retrain model at `/admin/train-model/`
- View all movies and predictions
- Manage users and data

## Model Performance

### Current Statistics

- **Training Accuracy**: 68%
- **Features**: 5 input parameters
- **Training Data**: 1000 synthetic samples
- **Validation**: 80/20 train-test split

### Success Factors Learned

1. **Budget Impact**: Movies >$100M have +20% success probability
2. **Genre Preference**: Action/Adventure/Sci-Fi genres favored
3. **Seasonal Release**: Summer/December releases perform better
4. **Director Influence**: Established directors add +20% success rate
5. **Cast Popularity**: Each point in cast score adds 2% success chance

## Future Enhancements

### Model Improvements

- Incorporate real historical box office data
- Add more features (marketing budget, production company, ratings)
- Implement ensemble methods (Random Forest, XGBoost)
- Real-time model retraining with new data

### Feature Additions

- Social media sentiment analysis
- Trailer performance metrics
- Competition analysis (release window conflicts)
- International vs domestic success prediction

### Technical Upgrades

- API endpoints for external integration
- Real-time streaming predictions
- Enhanced data visualization
- Mobile app development

## Business Value

### For Producers

- **Risk Assessment**: Evaluate investment opportunities
- **Budget Planning**: Optimize marketing and production spending
- **Release Strategy**: Choose optimal release timing
- **ROI Forecasting**: Predict return on investment

### For Distributors

- **Acquisition Decisions**: Select movies for distribution
- **Theater Allocation**: Plan screen distribution
- **Marketing Focus**: Prioritize promotional efforts
- **Revenue Optimization**: Maximize box office returns

### For Investors

- **Portfolio Planning**: Diversify movie investments
- **Due Diligence**: Assess project viability
- **Market Analysis**: Understand industry trends
- **Risk Management**: Minimize investment losses

This system represents a practical application of machine learning in the entertainment industry, providing actionable insights for movie industry stakeholders while demonstrating modern web development practices.
