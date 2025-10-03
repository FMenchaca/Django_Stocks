from django.shortcuts import render, redirect
from .models import Stock
from .forms import StockForm
from django.contrib import messages

def home(request):
    import requests
    import json

    if request.method == 'POST':
        ticker = request.POST['ticker']

        # Welcome to Alpha Vantage! Here is your API key: RIKN4VLDI44FLDEB.

        #https://www.alphavantage.co/query?function=SYMBOL_SEARCH&keywords=tesco&apikey=
        #https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol=IBM&apikey=
        
        api_request = requests.get("https://www.alphavantage.co/query?function=SYMBOL_SEARCH&keywords=" + ticker + "&apikey=RIKN4VLDI44FLDEB")
        try:
            api = json.loads(api_request.content)
        except Exception as e:
            api = "Error..."
        return render(request, 'home.html', {'api': api}) 

    else:
        return render(request, 'home.html', {'ticker': "Enter a Ticker symbol above"})


def about(request):
    return render(request, 'about.html', {})

def add_stock(request):
    import requests
    import json
    from django.shortcuts import redirect, render
    from django.contrib import messages
    # Assuming StockForm and Stock model are imported elsewhere or need to be here
    # from .forms import StockForm
    # from .models import Stock 

    if request.method == 'POST':
        # ... (POST logic remains the same)
        form = StockForm(request.POST or None)

        if form.is_valid():
            form.save()
            messages.success(request, ("Stock Has Been Added"))
            return redirect('add_stock')
            
    else: # This is the GET request logic
        # Retrieve all stock objects from the database
        ticker = Stock.objects.all() 
        output = []

        for ticker_item in ticker:
            # 1. Get the Ticker Symbol: Use the string representation of the object 
            #    (which Django often sets to the main field, like the ticker), 
            #    or explicitly use the model field name (e.g., ticker_item.symbol)
            stock_symbol = str(ticker_item) 

            api_request = requests.get(
                "https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol=" 
                + stock_symbol 
                + "&apikey=RIKN4VLDI44FLDEB"
            )
        
            try:
                api = json.loads(api_request.content)
                
                # FIX 1: Correctly define 'quote' using .get() for safety
                # Alpha Vantage's Global Quote returns data under the key "Global Quote"
                quote = api.get("Global Quote", {}) 

                if quote:
                    stock_data ={
                        "id": ticker_item.id,
                        # Safely retrieve data points, falling back to the DB symbol
                        "symbol": quote.get("01. symbol", stock_symbol), 
                        "price": quote.get("05. price", "N/A"),
                        "previous_close": quote.get("08. previous close", "N/A"),
                        "change": quote.get("09. change", "N/A"),
                        "percent_change": quote.get("10. change percent", "N/A"),
                    }
                else:
                    # Treat a missing 'Global Quote' key as an error (e.g., bad symbol, API limit)
                    raise ValueError("API returned valid JSON but no 'Global Quote' data.")


            except Exception as e:
                # This catches JSON errors, network errors, and the ValueError we raised above
                
                # FIX 2: Use str(ticker_item) or the correct field name to avoid 'AttributeError'
                stock_data = {
                    "id": ticker_item.id,
                    "symbol": stock_symbol, # Use the safely extracted symbol
                    "price": "Error",
                    "previous_close": "-",
                    "change": "-",
                    "percent_change": "-"
                }
            
            # FIX 3: Append the data inside the loop
            output.append(stock_data)

    return render(request, 'add_stock.html', {
        'output': output
    })

def delete(request, stock_id):
    item = Stock.objects.get(pk=stock_id)
    item.delete()
    messages.success(request, ("Stock Has Been Deleted"))
    return redirect(delete_stock)


def delete_stock(request):
    ticker = Stock.objects.all() 
    return render(request, 'delete_stock.html', {'ticker': ticker})
