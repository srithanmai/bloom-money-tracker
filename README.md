# 🌸 Bloom – Personal Money Tracker

Bloom is a personal finance management web application built with Python and Streamlit. It helps users track income, expenses, budgets, groceries, and savings commitments through a simple and user-friendly dashboard.

## ✨ Features

- **User Authentication:** Individual accounts for users.
- **Income Tracking:** Record and monitor different income sources.
- **Expense Tracking:** Organize expenses by category.
- **Budget Management:** Monitor monthly spending.
- **Grocery Tracking:** Record grocery purchases and item details.
- **Savings Commitments:** Track savings goals, amounts, and due dates.
- **Cloud Database:** Supabase integration for persistent data storage.
- **Data Privacy:** Row Level Security (RLS) to separate user records.
- **Responsive Interface:** Designed for convenient access across devices.

## 🛠️ Technologies Used

- Python
- Streamlit
- Supabase
- PostgreSQL
- SQL
- Git and GitHub

## 🏗️ Architecture

1. Users access the application through the Streamlit interface.
2. Supabase Authentication manages user accounts.
3. The application communicates with the Supabase database.
4. Row Level Security ensures users can access only their own records.

## 🔐 Security

- Supabase credentials are stored using Streamlit Secrets.
- Database access is protected using Row Level Security.
- Sensitive local files and credentials are excluded using `.gitignore`.

## 🚀 Live Application

[Open Bloom Money Tracker](PASTE_YOUR_STREAMLIT_APP_URL_HERE)

## 👩‍💻 Developer

Developed as a personal finance management project to explore Python application development, cloud database integration, authentication, and secure multi-user data management.
