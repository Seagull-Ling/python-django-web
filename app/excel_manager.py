# -*- coding: utf-8 -*-
import os
import openpyxl
from openpyxl.styles import Font
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def get_excel_path(filename):
    return os.path.join(DATA_DIR, filename)

def init_excel_files():
    files = [
        ('users.xlsx', ['userid', 'password']),
        ('salary_types.xlsx', ['salary_typeid', 'typename', 'hour_pay', 'plus_pay', 'base_pay']),
        ('departments.xlsx', ['dept_id', 'dept_name']),
        ('people.xlsx', ['peopleid', 'name', 'nation', 'sex', 'phone', 'email', 'address', 'birthday', 'date', 'allsalary', 'ptype_id', 'dept_id']),
        ('salary.xlsx', ['salaryid_id', 'hour', 'plus', 'forfeit', 'sub']),
        ('salary_records.xlsx', ['id', 'peopleid', 'year', 'month', 'hour', 'plus', 'forfeit', 'base_pay', 'total_salary', 'created_at']),
        ('yewu.xlsx', ['yewuid', 'yewupeopleid_id', 'title', 'person', 'beizhu', 'date', 'money', 'ispermiss', 'isover']),
        ('cards.xlsx', ['id', 'cardid_id', 'start', 'over', 'date', 'hours']),
    ]
    
    for filename, headers in files:
        filepath = get_excel_path(filename)
        if not os.path.exists(filepath):
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.append(headers)
            wb.save(filepath)

def read_excel(filename):
    filepath = get_excel_path(filename)
    if not os.path.exists(filepath):
        return []
    
    wb = openpyxl.load_workbook(filepath)
    ws = wb.active
    headers = [cell.value for cell in ws[1]]
    data = []
    
    for row in ws.iter_rows(min_row=2, values_only=True):
        row_dict = {}
        for i, header in enumerate(headers):
            if i < len(row):
                row_dict[header] = row[i]
            else:
                row_dict[header] = None
        data.append(row_dict)
    
    wb.close()
    return data

def write_excel(filename, data_list, append=True):
    filepath = get_excel_path(filename)
    
    if not os.path.exists(filepath):
        init_excel_files()
    
    wb = openpyxl.load_workbook(filepath)
    ws = wb.active
    
    if append:
        for data in data_list:
            headers = [cell.value for cell in ws[1]]
            row = []
            for header in headers:
                row.append(data.get(header, None))
            ws.append(row)
    else:
        ws.delete_rows(2, ws.max_row)
        if data_list:
            headers = list(data_list[0].keys())
            for data in data_list:
                row = []
                for header in headers:
                    row.append(data.get(header, None))
                ws.append(row)
    
    wb.save(filepath)
    wb.close()

def get_next_id(filename, id_field='id'):
    data = read_excel(filename)
    if not data:
        return 1
    max_id = 0
    for item in data:
        if item.get(id_field) is not None:
            try:
                current_id = int(item.get(id_field))
                if current_id > max_id:
                    max_id = current_id
            except:
                pass
    return max_id + 1

def filter_by_field(data_list, field, value):
    return [item for item in data_list if item.get(field) == value]

def get_by_id(data_list, id_value, id_field='id'):
    for item in data_list:
        if item.get(id_field) == id_value:
            return item
    return None
