from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import pandas as pd
from .utils import execute_dashboard_logic

def index(request):
    """
    Renders the frontend HTML.
    """
    return render(request, 'dashboard/index.html')

@csrf_exempt
def process_file(request):
    """
    Handles file upload, sends data to DuckDB, asks AI for SQL, returns JSON.
    Supports filtering via POST parameter 'filters'.
    """
    if request.method == 'POST':
        # Handle single or multiple files
        files = request.FILES.getlist('file') or request.FILES.getlist('files')
        
        if not files:
            return JsonResponse({"error": "No files uploaded"}, status=400)

        try:
            # 1. READ FILES INTO DATAFRAMES
            dfs = {}
            for f in files:
                if f.name.endswith('.xlsx'):
                    # Load all sheets from Excel file
                    sheets = pd.read_excel(f, sheet_name=None)
                    dfs.update(sheets)
                elif f.name.endswith('.csv'):
                    dfs[f.name] = pd.read_csv(f)
            
            if not dfs:
                return JsonResponse({"error": "No valid data found in uploaded files"}, status=400)
            
            # 2. GET FILTERS FROM REQUEST
            # The frontend sends filters as JSON string in POST body
            filters_json = request.POST.get('filters', '{}')
            
            # 3. EXECUTE AI SQL AGENT WITH FILTERS
            # This function:
            # - Loads data into DuckDB
            # - Detects domain and date columns
            # - Applies filters to create filtered view
            # - Generates KPIs and charts from filtered data
            dashboard_data = execute_dashboard_logic(dfs, filters_json)
            
            return JsonResponse(dashboard_data)

        except Exception as e:
            import traceback
            traceback.print_exc()
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Method not allowed"}, status=405)