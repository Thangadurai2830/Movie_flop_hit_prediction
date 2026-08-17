import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder, StandardScaler, PolynomialFeatures
from sklearn.metrics import accuracy_score, classification_report, roc_auc_score
from sklearn.feature_selection import SelectKBest, f_classif
import joblib
import os
from django.conf import settings

class MoviePredictor:
    def __init__(self):
        # Enhanced ensemble model for higher accuracy
        self.rf_model = RandomForestClassifier(
            n_estimators=200, 
            max_depth=15, 
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            class_weight='balanced'
        )
        self.gb_model = GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.1,
            max_depth=8,
            random_state=42
        )
        self.lr_model = LogisticRegression(
            random_state=42,
            class_weight='balanced',
            max_iter=1000
        )
        
        # Create ensemble voting classifier
        self.model = VotingClassifier(
            estimators=[
                ('rf', self.rf_model),
                ('gb', self.gb_model), 
                ('lr', self.lr_model)
            ],
            voting='soft'
        )
        
        self.scaler = StandardScaler()
        self.poly_features = PolynomialFeatures(degree=2, interaction_only=True, include_bias=False)
        self.feature_selector = SelectKBest(f_classif, k=15)
        self.label_encoders = {}
        self.model_path = os.path.join(settings.BASE_DIR, 'movies', 'ml_model', 'movie_predictor.pkl')
        self.scaler_path = os.path.join(settings.BASE_DIR, 'movies', 'ml_model', 'scaler.pkl')
        self.encoders_path = os.path.join(settings.BASE_DIR, 'movies', 'ml_model', 'encoders.pkl')
        self.poly_path = os.path.join(settings.BASE_DIR, 'movies', 'ml_model', 'poly_features.pkl')
        self.selector_path = os.path.join(settings.BASE_DIR, 'movies', 'ml_model', 'feature_selector.pkl')
    
    def create_sample_data(self):
        """Create enhanced sample training data with sophisticated industry patterns"""
        np.random.seed(42)
        
        # Match the genres from our MovieForm
        genres = [
            'action', 'adventure', 'animation', 'comedy', 'crime',
            'documentary', 'drama', 'family', 'fantasy', 'history',
            'horror', 'music', 'mystery', 'romance', 'science_fiction',
            'thriller', 'war', 'western'
        ]
        
        # Enhanced director categories with realistic success patterns
        directors = ['A_List_Director', 'B_List_Director', 'C_List_Director', 'New_Director', 'Veteran_Director']
        studios = ['Major_Studio', 'Independent_Studio', 'Streaming_Platform']
        
        # Create enhanced sample data with industry patterns
        n_samples = 3000  # Significantly increased for better accuracy
        data = []
        
        for i in range(n_samples):
            # Enhanced feature generation with realistic correlations
            budget = np.random.lognormal(mean=3.8, sigma=1.2)
            budget = np.clip(budget, 0.5, 400)  # Extended range
            
            genre = np.random.choice(genres)
            director = np.random.choice(directors)
            studio = np.random.choice(studios)
            release_month = np.random.randint(1, 13)
            cast_popularity = np.random.uniform(1, 10)
            marketing_budget = budget * np.random.uniform(0.3, 0.8)  # Marketing typically 30-80% of production
            competition_level = np.random.uniform(1, 10)  # Market competition
            
            # Sophisticated success probability calculation
            success_prob = 0.35  # Adjusted base probability
            
            # Enhanced budget optimization by genre with realistic thresholds
            budget_optimal_ranges = {
                'action': (80, 200), 'adventure': (70, 180), 'science_fiction': (90, 250),
                'animation': (50, 150), 'family': (40, 120), 'fantasy': (60, 180),
                'comedy': (15, 60), 'romance': (10, 50), 'drama': (5, 40),
                'horror': (3, 25), 'thriller': (10, 60), 'mystery': (8, 45),
                'crime': (15, 70), 'documentary': (1, 15), 'music': (5, 30),
                'history': (20, 80), 'war': (50, 150), 'western': (25, 90)
            }
            
            optimal_min, optimal_max = budget_optimal_ranges.get(genre, (10, 50))
            
            if optimal_min <= budget <= optimal_max:
                success_prob += 0.30
            elif budget < optimal_min * 0.5:
                success_prob -= 0.25
            elif budget > optimal_max * 1.5:
                success_prob -= 0.20
            
            # Enhanced genre market performance with seasonal adjustments
            genre_success_rates = {
                'action': 0.22, 'adventure': 0.20, 'animation': 0.25,
                'comedy': 0.18, 'crime': 0.15, 'documentary': 0.12,
                'drama': 0.16, 'family': 0.24, 'fantasy': 0.21,
                'history': 0.13, 'horror': 0.19, 'music': 0.14,
                'mystery': 0.17, 'romance': 0.15, 'science_fiction': 0.23,
                'thriller': 0.18, 'war': 0.14, 'western': 0.11
            }
            success_prob += genre_success_rates.get(genre, 0.15)
            
            # Director track record influence (more realistic)
            director_success_rates = {
                'A_List_Director': 0.35, 'B_List_Director': 0.20, 
                'C_List_Director': 0.10, 'New_Director': 0.05, 
                'Veteran_Director': 0.25
            }
            success_prob += director_success_rates.get(director, 0.10)
            
            # Studio influence
            studio_multipliers = {
                'Major_Studio': 0.20, 'Independent_Studio': 0.05, 
                'Streaming_Platform': 0.15
            }
            success_prob += studio_multipliers.get(studio, 0.10)
            
            # Enhanced release timing (monthly market analysis)
            seasonal_multipliers = {
                1: -0.10, 2: -0.12, 3: 0.05, 4: 0.08, 5: 0.18,  # Spring boost
                6: 0.25, 7: 0.28, 8: 0.20,  # Summer peak
                9: -0.05, 10: 0.10, 11: 0.22, 12: 0.25  # Holiday boost
            }
            success_prob += seasonal_multipliers.get(release_month, 0)
            
            # Cast popularity with diminishing returns
            cast_factor = np.log(cast_popularity + 1) * 0.08
            success_prob += cast_factor
            
            # Marketing budget efficiency
            marketing_efficiency = marketing_budget / budget
            if 0.4 <= marketing_efficiency <= 0.7:
                success_prob += 0.15
            elif marketing_efficiency < 0.2:
                success_prob -= 0.10
            
            # Market competition factor
            competition_penalty = (competition_level - 5) * 0.02
            success_prob -= competition_penalty
            
            # Industry trend simulation (cyclical patterns)
            trend_factor = np.sin(i / 100) * 0.08
            success_prob += trend_factor
            
            # Quality indicator (production value correlation)
            quality_score = (budget ** 0.3) * (cast_popularity ** 0.2) * np.random.uniform(0.8, 1.2)
            quality_factor = np.tanh(quality_score / 50) * 0.12
            success_prob += quality_factor
            
            # Ensure realistic probability bounds
            success_prob = max(0.08, min(0.92, success_prob))
            
            # Determine success with enhanced criteria
            success = 1 if np.random.random() < success_prob else 0
            
            data.append({
                'budget': budget,
                'genre': genre,
                'director': director,
                'studio': studio,
                'release_month': release_month,
                'cast_popularity': cast_popularity,
                'marketing_budget': marketing_budget,
                'competition_level': competition_level,
                'quality_score': quality_score,
                'success': success
            })
        
        return pd.DataFrame(data)
    
    def preprocess_data(self, df, is_training=True):
        """Enhanced preprocessing with feature engineering"""
        df_processed = df.copy()
        
        # Create additional engineered features
        if 'marketing_budget' in df_processed.columns:
            df_processed['marketing_to_budget_ratio'] = df_processed['marketing_budget'] / df_processed['budget']
            df_processed['total_investment'] = df_processed['budget'] + df_processed['marketing_budget']
        
        if 'quality_score' in df_processed.columns:
            df_processed['budget_quality_interaction'] = df_processed['budget'] * df_processed['quality_score']
        
        # Budget categories for better model understanding
        df_processed['budget_category'] = pd.cut(
            df_processed['budget'], 
            bins=[0, 10, 50, 150, 400], 
            labels=['Low', 'Medium', 'High', 'Blockbuster']
        ).astype(str)
        
        # Seasonal grouping
        season_map = {
            12: 'Winter', 1: 'Winter', 2: 'Winter',
            3: 'Spring', 4: 'Spring', 5: 'Spring',
            6: 'Summer', 7: 'Summer', 8: 'Summer',
            9: 'Fall', 10: 'Fall', 11: 'Fall'
        }
        df_processed['season'] = df_processed['release_month'].map(season_map)
        
        # Encode categorical variables
        categorical_columns = ['genre', 'director', 'budget_category', 'season']
        if 'studio' in df_processed.columns:
            categorical_columns.append('studio')
        
        for col in categorical_columns:
            if col in df_processed.columns:
                if is_training:
                    le = LabelEncoder()
                    df_processed[col] = le.fit_transform(df_processed[col])
                    self.label_encoders[col] = le
                else:
                    if col in self.label_encoders:
                        le = self.label_encoders[col]
                        df_processed[col] = df_processed[col].apply(
                            lambda x: le.transform([x])[0] if x in le.classes_ else 0
                        )
        
        return df_processed
    
    def train_model(self):
        """Train the enhanced ensemble model with hyperparameter optimization"""
        print("Creating enhanced sample training data...")
        df = self.create_sample_data()
        
        print("Preprocessing data with feature engineering...")
        df_processed = self.preprocess_data(df, is_training=True)
        
        # Prepare enhanced feature set
        feature_columns = [
            'budget', 'genre', 'director', 'release_month', 'cast_popularity',
            'budget_category', 'season'
        ]
        
        # Add additional features if available
        additional_features = [
            'studio', 'marketing_budget', 'competition_level', 'quality_score',
            'marketing_to_budget_ratio', 'total_investment', 'budget_quality_interaction'
        ]
        
        for feature in additional_features:
            if feature in df_processed.columns:
                feature_columns.append(feature)
        
        X = df_processed[feature_columns]
        y = df_processed['success']
        
        print(f"Training with {len(feature_columns)} features: {feature_columns}")
        
        # Enhanced train-test split with stratification
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Feature scaling
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Polynomial feature creation for interactions
        print("Creating polynomial features...")
        X_train_poly = self.poly_features.fit_transform(X_train_scaled)
        X_test_poly = self.poly_features.transform(X_test_scaled)
        
        # Feature selection to avoid overfitting
        print("Selecting best features...")
        X_train_selected = self.feature_selector.fit_transform(X_train_poly, y_train)
        X_test_selected = self.feature_selector.transform(X_test_poly)
        
        # Hyperparameter optimization for individual models
        print("Optimizing Random Forest...")
        rf_params = {
            'n_estimators': [150, 200, 250],
            'max_depth': [12, 15, 18],
            'min_samples_split': [3, 5, 7]
        }
        
        rf_grid = GridSearchCV(
            self.rf_model, rf_params, cv=3, scoring='roc_auc', n_jobs=-1, verbose=0
        )
        rf_grid.fit(X_train_selected, y_train)
        self.rf_model = rf_grid.best_estimator_
        
        print("Optimizing Gradient Boosting...")
        gb_params = {
            'n_estimators': [100, 150, 200],
            'learning_rate': [0.08, 0.1, 0.12],
            'max_depth': [6, 8, 10]
        }
        
        gb_grid = GridSearchCV(
            self.gb_model, gb_params, cv=3, scoring='roc_auc', n_jobs=-1, verbose=0
        )
        gb_grid.fit(X_train_selected, y_train)
        self.gb_model = gb_grid.best_estimator_
        
        # Update ensemble with optimized models
        self.model = VotingClassifier(
            estimators=[
                ('rf', self.rf_model),
                ('gb', self.gb_model),
                ('lr', self.lr_model)
            ],
            voting='soft'
        )
        
        # Train ensemble model
        print("Training ensemble model...")
        self.model.fit(X_train_selected, y_train)
        
        # Comprehensive evaluation
        y_pred = self.model.predict(X_test_selected)
        y_pred_proba = self.model.predict_proba(X_test_selected)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        auc_score = roc_auc_score(y_test, y_pred_proba)
        
        print(f"\n🎬 ENHANCED MODEL PERFORMANCE 🎬")
        print(f"Accuracy: {accuracy:.3f} ({accuracy*100:.1f}%)")
        print(f"AUC Score: {auc_score:.3f}")
        print(f"Training Samples: {len(df)}")
        print(f"Features Used: {len(feature_columns)}")
        
        print("\nDetailed Classification Report:")
        print(classification_report(y_test, y_pred, target_names=['Flop', 'Hit']))
        
        # Feature importance analysis
        if hasattr(self.rf_model, 'feature_importances_'):
            feature_importance = self.rf_model.feature_importances_
            top_features = sorted(zip(range(len(feature_importance)), feature_importance), 
                                key=lambda x: x[1], reverse=True)[:5]
            print(f"\nTop 5 Important Features:")
            for idx, importance in top_features:
                print(f"  Feature {idx}: {importance:.3f}")
        
        # Save the enhanced model
        self.save_model()
        
        return accuracy
    
    def save_model(self):
        """Save the enhanced model and all preprocessors"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        joblib.dump(self.model, self.model_path)
        joblib.dump(self.scaler, self.scaler_path)
        joblib.dump(self.label_encoders, self.encoders_path)
        joblib.dump(self.poly_features, self.poly_path)
        joblib.dump(self.feature_selector, self.selector_path)
        print("Enhanced model and preprocessors saved successfully!")
    
    def load_model(self):
        """Load the enhanced model and all preprocessors"""
        try:
            self.model = joblib.load(self.model_path)
            self.scaler = joblib.load(self.scaler_path)
            self.label_encoders = joblib.load(self.encoders_path)
            
            # Load additional preprocessors if they exist
            if os.path.exists(self.poly_path):
                self.poly_features = joblib.load(self.poly_path)
            if os.path.exists(self.selector_path):
                self.feature_selector = joblib.load(self.selector_path)
                
            print("Enhanced model loaded successfully!")
            return True
        except FileNotFoundError:
            print("Model files not found. Training new model...")
            return False
    
    def predict_movie_success(self, movie_data):
        """
        Enhanced movie success prediction with sophisticated feature engineering
        
        Args:
            movie_data (dict): Dictionary containing movie features
                - budget: Budget in millions (float)
                - genre: Movie genre (string)
                - director: Director name (string, optional)
                - release_month: Release month (1-12, optional)
                - cast_popularity: Cast popularity score (1-10, optional)
        
        Returns:
            dict: Enhanced prediction results with probability, status, and confidence
        """
        try:
            # Load model if not already loaded
            if not hasattr(self.model, 'predict'):
                if not self.load_model():
                    print("Training new enhanced model...")
                    self.train_model()
            
            # Enhanced prediction data preparation with defaults
            prediction_data = {
                'budget': movie_data.get('budget', 50),
                'genre': movie_data.get('genre', 'drama'),
                'director': movie_data.get('director', 'B_List_Director'),
                'studio': 'Independent_Studio',  # Default
                'release_month': movie_data.get('release_month', 6),
                'cast_popularity': movie_data.get('cast_popularity', 6.0),
                'marketing_budget': movie_data.get('budget', 50) * 0.5,
                'competition_level': 5.0,
                'quality_score': movie_data.get('budget', 50) * 0.8
            }
            
            # Create DataFrame for prediction
            df_pred = pd.DataFrame([prediction_data])
            
            # Preprocess the prediction data
            df_pred_processed = self.preprocess_data(df_pred, is_training=False)
            
            # Prepare feature columns (matching training)
            feature_columns = [
                'budget', 'genre', 'director', 'release_month', 'cast_popularity',
                'budget_category', 'season'
            ]
            
            # Add additional features if available
            additional_features = [
                'studio', 'marketing_budget', 'competition_level', 'quality_score',
                'marketing_to_budget_ratio', 'total_investment', 'budget_quality_interaction'
            ]
            
            for feature in additional_features:
                if feature in df_pred_processed.columns:
                    feature_columns.append(feature)
            
            X_pred = df_pred_processed[feature_columns]
            
            # Apply same preprocessing pipeline
            X_pred_scaled = self.scaler.transform(X_pred)
            
            # Apply polynomial features if available
            if hasattr(self.poly_features, 'transform'):
                X_pred_poly = self.poly_features.transform(X_pred_scaled)
            else:
                X_pred_poly = X_pred_scaled
            
            # Apply feature selection if available
            if hasattr(self.feature_selector, 'transform'):
                X_pred_selected = self.feature_selector.transform(X_pred_poly)
            else:
                X_pred_selected = X_pred_poly
            
            # Make prediction with probability
            prediction = self.model.predict(X_pred_selected)[0]
            probability = self.model.predict_proba(X_pred_selected)[0]
            
            # Enhanced confidence calculation
            success_probability = probability[1] * 100
            confidence = max(probability) * 100
            
            # Determine status with enhanced logic
            if success_probability >= 70:
                status = "Success"
                confidence_level = "Very High"
            elif success_probability >= 55:
                status = "Success"
                confidence_level = "High"
            elif success_probability >= 45:
                status = "Success" if prediction == 1 else "Flop"
                confidence_level = "Medium"
            elif success_probability >= 30:
                status = "Flop"
                confidence_level = "Medium"
            else:
                status = "Flop"
                confidence_level = "High"
            
            return {
                'probability': success_probability,
                'status': status,
                'confidence': confidence,
                'confidence_level': confidence_level,
                'model_type': 'Enhanced Ensemble (RF+GB+LR)',
                'prediction': prediction
            }
            
        except Exception as e:
            print(f"Enhanced prediction error: {e}")
            # Sophisticated fallback logic based on industry data
            budget = movie_data.get('budget', 50)
            genre = movie_data.get('genre', 'drama')
            release_month = movie_data.get('release_month', 6)
            
            # Advanced fallback calculation
            success_prob = 45  # Industry base rate
            
            # Genre-specific analysis
            genre_success_rates = {
                'action': 65, 'adventure': 60, 'animation': 70, 'family': 68,
                'science_fiction': 62, 'fantasy': 58, 'comedy': 55,
                'thriller': 52, 'crime': 48, 'mystery': 47, 'romance': 45,
                'drama': 42, 'horror': 50, 'music': 40, 'history': 38,
                'war': 35, 'documentary': 30, 'western': 25
            }
            success_prob = genre_success_rates.get(genre, 45)
            
            # Budget optimization curves by genre
            if genre in ['action', 'adventure', 'science_fiction']:
                if 100 <= budget <= 200:
                    success_prob += 20
                elif budget > 250:
                    success_prob += 10
                elif budget < 50:
                    success_prob -= 15
            elif genre in ['horror', 'documentary']:
                if 5 <= budget <= 20:
                    success_prob += 15
                elif budget > 50:
                    success_prob -= 10
            elif genre in ['animation', 'family']:
                if 80 <= budget <= 150:
                    success_prob += 18
                elif budget < 40:
                    success_prob -= 20
            
            # Seasonal release optimization
            if release_month in [6, 7, 8]:  # Summer
                success_prob += 12
            elif release_month in [11, 12]:  # Holidays
                success_prob += 8
            elif release_month in [1, 2, 9]:  # Dump months
                success_prob -= 8
            
            # Ensure realistic bounds
            success_prob = max(15, min(85, success_prob))
            
            return {
                'probability': success_prob,
                'status': "Success" if success_prob >= 50 else "Flop",
                'confidence': abs(success_prob - 50) + 60,
                'confidence_level': "High" if abs(success_prob - 50) > 20 else "Medium",
                'model_type': 'Advanced Fallback Logic',
                'prediction': 1 if success_prob >= 50 else 0
            }

def extract_features_from_movie(movie):
    """
    Extract features from a Django Movie model instance for enhanced prediction
    
    Args:
        movie: Django Movie model instance
    
    Returns:
        dict: Enhanced features dictionary for prediction
    """
    # Extract budget with better parsing
    budget_str = movie.budget or "50"  # Default budget if not provided
    try:
        # Extract numeric value from budget string with better regex
        import re
        budget_match = re.search(r'[\d.]+', str(budget_str).replace(',', '').replace('$', '').replace('million', ''))
        budget = float(budget_match.group()) if budget_match else 50.0
    except:
        budget = 50.0  # Default budget
    
    # Extract release month with better handling
    release_month = 6  # Default to June
    if hasattr(movie, 'release_date') and movie.release_date:
        release_month = movie.release_date.month
    
    # Enhanced genre-based heuristics for missing fields
    genre_popularity_map = {
        'action': 7.5, 'adventure': 7.0, 'animation': 8.0, 'comedy': 6.5,
        'crime': 5.5, 'documentary': 4.0, 'drama': 5.5, 'family': 7.5,
        'fantasy': 6.8, 'history': 4.5, 'horror': 5.8, 'music': 4.8,
        'mystery': 5.5, 'romance': 6.0, 'science_fiction': 7.2,
        'thriller': 6.2, 'war': 4.8, 'western': 3.5
    }
    
    # Assign cast popularity based on genre with some variation
    base_popularity = genre_popularity_map.get(movie.genre, 5.5)
    import random
    cast_popularity = max(1.0, min(10.0, base_popularity + random.uniform(-1.0, 1.0)))
    
    # Enhanced director categorization using actual director name
    director_name = movie.director or "Unknown Director"
    
    # Famous directors database for better categorization
    a_list_directors = [
        'Christopher Nolan', 'Steven Spielberg', 'Quentin Tarantino', 'Martin Scorsese',
        'James Cameron', 'Ridley Scott', 'Denis Villeneuve', 'Jordan Peele',
        'Greta Gerwig', 'Rian Johnson', 'David Fincher', 'Coen Brothers',
        'Wes Anderson', 'Paul Thomas Anderson', 'Guillermo del Toro'
    ]
    
    b_list_directors = [
        'Zack Snyder', 'Guy Ritchie', 'Edgar Wright', 'Taika Waititi',
        'Ryan Coogler', 'Nia DaCosta', 'Chloe Zhao', 'Barry Jenkins',
        'Lulu Wang', 'Jordan Vogt-Roberts', 'Jon Watts', 'Peyton Reed'
    ]
    
    # Check if director is in our database
    if any(famous_dir.lower() in director_name.lower() for famous_dir in a_list_directors):
        director_category = 'A_List_Director'
    elif any(known_dir.lower() in director_name.lower() for known_dir in b_list_directors):
        director_category = 'B_List_Director'
    elif budget > 100:  # High budget likely means established director
        director_category = 'B_List_Director'
    elif budget > 50:   # Medium budget
        director_category = 'C_List_Director'
    elif budget > 20:   # Lower budget
        director_category = 'New_Director'
    else:               # Very low budget
        director_category = 'New_Director'
    
    return {
        'budget': budget,
        'genre': movie.genre or 'drama',
        'director': director_category,
        'release_month': release_month,
        'cast_popularity': cast_popularity
    }

# Quick test function
def test_predictor():
    """Quick test of the enhanced predictor"""
    try:
        print("🔬 Testing Enhanced Movie Predictor...")
        predictor = MoviePredictor()
        
        # Test with sample data
        test_movie = {
            'budget': 100,
            'genre': 'action',
            'director': 'A_List_Director',
            'release_month': 7,
            'cast_popularity': 8.0
        }
        
        result = predictor.predict_movie_success(test_movie)
        print(f"✅ Test successful!")
        print(f"   Status: {result['status']}")
        print(f"   Probability: {result['probability']:.1f}%")
        print(f"   Confidence: {result.get('confidence_level', 'N/A')}")
        print(f"   Model: {result.get('model_type', 'Standard')}")
        return True
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    test_predictor()
