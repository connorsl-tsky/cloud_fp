(remember to turn this to a PDF for submission)

# Q1
**Explain three machine learning models (Linear Regression, Random Forest, Gradient Boosting) in 200 words or less total, and select one to predict Customer Lifetime Value (CLV) ('How can we predict which customers are likely to generate the most long-term revenue?') and why**

Linear Regression is a model that takes two continuous, numerical datasets and calculates the correlation between the two datasets (as the value of one dataset increases, does the value of the other dataset increase or decrease? And how strong is this relationship?) as well as produces a formula to predict the value of the dependent dataset from a value in the independent dataset. Random Forest is a model that builds many decisions trees, trains them independently on distinct random sets of the input data, produces a classificatoin or regression from each tree then aggregates the results of all trees as the final output. Gradient Boosting is a model that trains many trees on categorical or numerical data on the errors of the previous tree (where the first tree uses the ground truth labels), such that the final prediction will alter the prediction to take into account the errors predicted by the previous tree. 

I believe Random Forest would be the bets model to determine the Customer Lifetime Value, as it is capable of processing numerical or categorical data, it's more stable than Gradient Boosting, and less computationally expensive than Gradient Boosting especially for customer data which can be very large and noisy.

Sources:
 - https://www.geeksforgeeks.org/machine-learning/gradient-boosting-vs-random-forest/
 - https://www.geeksforgeeks.org/machine-learning/random-forest-algorithm-in-machine-learning/
 - https://www.geeksforgeeks.org/machine-learning/ml-gradient-boosting/

# Q7
**What products or product categories are commonly purchased together?**

For this we used the 3 provided files (400_households.csv, 400_products.csv and 400_transactions.csv) which were loaded into the database. The transactions are joined with the products to get the category of each item and then we count how many baskets have each pair of categories. This is all done in one SQL query so the page updates whenever new data gets uploaded. The page shows the top 10 pairs as a bar chart.

The most common pair was Grocery Staple + Produce which showed up in 34.8% of baskets (2,864 out of 8,238), with Dairy + Grocery Staple right behind at 34.5%. Grocery staples were in 7 of the top 10 pairs and the other common categories were dairy, produce and bakery, so most trips are pretty much a regular grocery run of staples and fresh food.

The retailer could use this by putting bakery, dairy and produce closer to the grocery staples so people grab them on the same trip. It could also bundle common pairs like dairy + bakery as a deal or put a coupon on one item in a pair to get people to buy the other one too.
