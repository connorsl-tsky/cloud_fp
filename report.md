(remember to turn this to a PDF for submission)

# Q1
**Explain three machine learning models (Linear Regression, Random Forest, Gradient Boosting) in 200 words or less total, and select one to predict Customer Lifetime Value (CLV) ('How can we predict which customers are likely to generate the most long-term revenue?') and why**

Linear Regression is a model that takes two continuous, numerical datasets and calculates the correlation between the two datasets (as the value of one dataset increases, does the value of the other dataset increase or decrease? And how strong is this relationship?) as well as produces a formula to predict the value of the dependent dataset from a value in the independent dataset. Random Forest is a model that builds many decisions trees, trains them independently on distinct random sets of the input data, produces a classificatoin or regression from each tree then aggregates the results of all trees as the final output. Gradient Boosting is a model that trains many trees on categorical or numerical data on the errors of the previous tree (where the first tree uses the ground truth labels), such that the final prediction will alter the prediction to take into account the errors predicted by the previous tree. 

I believe Random Forest would be the bets model to determine the Customer Lifetime Value, as it is capable of processing numerical or categorical data, it's more stable than Gradient Boosting, and less computationally expensive than Gradient Boosting especially for customer data which can be very large and noisy.

Sources:
 - https://www.geeksforgeeks.org/machine-learning/gradient-boosting-vs-random-forest/
 - https://www.geeksforgeeks.org/machine-learning/random-forest-algorithm-in-machine-learning/
 - https://www.geeksforgeeks.org/machine-learning/ml-gradient-boosting/