"""
Auto Repair Shop Management System - Professional Edition
DARK MODE with Professional Design, Printing & Invoicing
"""

import sqlite3
import datetime
import hashlib
import tkinter as tk
from tkinter import ttk, messagebox, font, filedialog
from tkinter.scrolledtext import ScrolledText
from dataclasses import dataclass
from enum import Enum
from typing import Optional, List, Dict
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import shutil
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, legal
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
import webbrowser
import tempfile

# ==================== ENUMS & DATA CLASSES ====================

class UserRole(Enum):
    ADMIN = "Administrator"
    MANAGER = "Manager"
    TECHNICIAN = "Technician"
    SERVICE_WRITER = "Service Advisor"

class RepairOrderStatus(Enum):
    ESTIMATE = "📝 Estimate"
    IN_PROGRESS = "🔧 In Progress"
    WAITING_PARTS = "⏳ Waiting Parts"
    COMPLETED = "✅ Completed"
    INVOICED = "💰 Invoiced"

class PartSource(Enum):
    NAPA = "NAPA"
    OREILLY = "O'Reilly"
    AUTOZONE = "AutoZone"
    ADVANCE = "Advance Auto"
    OTHER = "Other Supplier"

@dataclass
class Customer:
    id: Optional[int]
    first_name: str
    last_name: str
    phone: str
    email: str
    address: str
    city: str
    state: str
    zip_code: str
    created_date: str

@dataclass
class Vehicle:
    id: Optional[int]
    customer_id: int
    vin: str
    year: int
    make: str
    model: str
    trim: str
    license_plate: str
    color: str
    mileage: int

@dataclass
class Part:
    id: Optional[int]
    part_number: str
    description: str
    quantity: int
    cost: float
    retail_price: float
    source: PartSource
    location: str
    minimum_stock: int

@dataclass
class User:
    id: Optional[int]
    username: str
    password_hash: str
    role: UserRole
    first_name: str
    last_name: str
    employee_id: str
    hourly_rate: float
    active: bool

@dataclass
class InvoiceItem:
    description: str
    quantity: int
    unit_price: float
    total: float

# ==================== DARK THEME ====================

class DarkTheme:
    """Professional Dark Mode color scheme and styling"""
    
    # Professional dark color palette
    COLORS = {
        'primary': '#0d1117',        # Almost black
        'primary_light': '#161b22',
        'primary_dark': '#010409',
        'secondary': '#2dba4e',       # Matrix green
        'secondary_light': '#3ecf60',
        'secondary_dark': '#23963d',
        'accent': '#f85149',           # GitHub red
        'accent_light': '#f9756c',
        'accent_dark': '#da3633',
        'success': '#2dba4e',          # Green
        'success_light': '#3ecf60',
        'success_dark': '#23963d',
        'warning': '#f0883e',          # Orange
        'warning_light': '#f5a35c',
        'warning_dark': '#d06b2a',
        'info': '#58a6ff',              # Blue
        'bg_primary': '#0d1117',        # Dark background
        'bg_secondary': '#161b22',      # Slightly lighter dark
        'bg_tertiary': '#21262d',       # Card background
        'text_primary': '#f0f6fc',      # Almost white
        'text_secondary': '#8b949e',    # Light gray
        'text_light': '#6e7681',        # Medium gray
        'border': '#30363d',             # Dark border
        'border_focus': '#2dba4e',       # Green border for focus
        'shadow': '#000000',
        'hover': '#2d333b',
        'selected': '#1f6feb',
        'card_bg': '#21262d',
        'header_bg': '#161b22',
        'header_fg': '#f0f6fc',
        'status_success': '#2dba4e',
        'status_warning': '#f0883e',
        'status_danger': '#f85149',
        'status_info': '#58a6ff',
    }
    
    # Professional fonts (keeping same for readability)
    FONTS = {
        'heading': ('Segoe UI', 24, 'bold'),
        'subheading': ('Segoe UI', 18, 'bold'),
        'title': ('Segoe UI', 14, 'bold'),
        'body': ('Segoe UI', 10),
        'small': ('Segoe UI', 9),
        'button': ('Segoe UI', 10, 'bold'),
        'mono': ('Consolas', 10),
    }
    
    def __init__(self):
        self.colors = self.COLORS.copy()
    
    def style_button(self, button, style='primary'):
        """Apply professional button styling for dark mode"""
        colors = {
            'primary': self.colors['secondary'],
            'secondary': self.colors['info'],
            'success': self.colors['success'],
            'warning': self.colors['warning'],
            'danger': self.colors['accent'],
        }
        color = colors.get(style, self.colors['secondary'])
        
        button.configure(
            bg=color,
            fg='white',
            font=self.FONTS['button'],
            relief='flat',
            bd=0,
            padx=20,
            pady=10,
            cursor='hand2',
            activebackground=self._lighten_color(color),
            activeforeground='white'
        )
        
        # Hover effect
        def on_enter(e):
            button['background'] = self._lighten_color(color)
        
        def on_leave(e):
            button['background'] = color
        
        button.bind('<Enter>', on_enter)
        button.bind('<Leave>', on_leave)
    
    def _lighten_color(self, color, factor=0.1):
        """Lighten a color for hover effects"""
        if color.startswith('#'):
            r = int(color[1:3], 16)
            g = int(color[3:5], 16)
            b = int(color[5:7], 16)
            r = min(255, int(r + (255 - r) * factor))
            g = min(255, int(g + (255 - g) * factor))
            b = min(255, int(b + (255 - b) * factor))
            return f'#{r:02x}{g:02x}{b:02x}'
        return color


# ==================== MODERN WIDGETS (Dark Mode) ====================

class ModernEntry(tk.Frame):
    """Professional entry widget with label - Dark Mode"""
    
    def __init__(self, master, label='', placeholder='', show=None, width=None, **kwargs):
        super().__init__(master, bg=master['bg'] if master else '#0d1117')
        self.theme = DarkTheme()
        
        # Label
        if label:
            self.label = tk.Label(
                self,
                text=label,
                font=self.theme.FONTS['body'],
                bg=self['bg'],
                fg=self.theme.colors['text_secondary'],
                anchor='w'
            )
            self.label.pack(fill='x', pady=(0, 5))
        
        # Entry container with border
        self.entry_frame = tk.Frame(
            self,
            bg=self.theme.colors['border'],
            bd=1,
            relief='solid'
        )
        self.entry_frame.pack(fill='x')
        
        # Entry
        self.entry = tk.Entry(
            self.entry_frame,
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            insertbackground=self.theme.colors['secondary'],
            relief='flat',
            bd=0,
            highlightthickness=0,
            show=show,
            **kwargs
        )
        self.entry.pack(fill='x', padx=10, pady=8)
        
        # Placeholder handling
        self.placeholder = placeholder
        self.placeholder_active = False
        self.placeholder_color = self.theme.colors['text_light']
        self.normal_color = self.theme.colors['text_primary']
        
        if placeholder:
            self._set_placeholder()
            self.entry.bind('<FocusIn>', self._clear_placeholder)
            self.entry.bind('<FocusOut>', self._set_placeholder)
        
        # Focus border effect
        self.entry.bind('<FocusIn>', self._on_focus_in)
        self.entry.bind('<FocusOut>', self._on_focus_out)
        self.entry.bind('<KeyRelease>', self._on_key_release)
    
    def _on_focus_in(self, event):
        self.entry_frame.configure(bg=self.theme.colors['secondary'])
    
    def _on_focus_out(self, event):
        self.entry_frame.configure(bg=self.theme.colors['border'])
    
    def _on_key_release(self, event):
        if self.placeholder_active and self.entry.get() != self.placeholder:
            self.placeholder_active = False
            self.entry.configure(fg=self.normal_color)
    
    def _set_placeholder(self, event=None):
        if not self.entry.get():
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self.placeholder)
            self.entry.configure(fg=self.placeholder_color)
            self.placeholder_active = True
    
    def _clear_placeholder(self, event=None):
        if self.placeholder_active:
            self.entry.delete(0, tk.END)
            self.entry.configure(fg=self.normal_color)
            self.placeholder_active = False
    
    def get(self):
        if self.placeholder_active:
            return ''
        return self.entry.get()
    
    def set(self, value):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, str(value))
        self.entry.configure(fg=self.normal_color)
        self.placeholder_active = False


class ModernCombo(ttk.Combobox):
    """Professional combobox with dark mode styling"""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.theme = DarkTheme()
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            'Modern.TCombobox',
            fieldbackground=self.theme.colors['bg_tertiary'],
            background=self.theme.colors['bg_tertiary'],
            foreground=self.theme.colors['text_primary'],
            arrowcolor=self.theme.colors['secondary'],
            padding=8,
            borderwidth=1,
            relief='solid'
        )
        style.map('Modern.TCombobox',
                  fieldbackground=[('readonly', self.theme.colors['bg_tertiary']),
                                   ('disabled', self.theme.colors['bg_secondary'])],
                  foreground=[('readonly', self.theme.colors['text_primary']),
                             ('disabled', self.theme.colors['text_light'])])
        
        self.configure(style='Modern.TCombobox', font=self.theme.FONTS['body'])


class ModernCard(tk.Frame):
    """Professional card widget with dark mode styling"""
    
    def __init__(self, master, title='', **kwargs):
        super().__init__(
            master,
            bg=DarkTheme().COLORS['card_bg'],
            highlightbackground=DarkTheme().COLORS['border'],
            highlightthickness=1,
            bd=0,
            **kwargs
        )
        self.theme = DarkTheme()
        
        # Header
        if title:
            self.header = tk.Frame(
                self,
                bg=self.theme.colors['header_bg'],
                height=40
            )
            self.header.pack(fill='x')
            self.header.pack_propagate(False)
            
            self.title_label = tk.Label(
                self.header,
                text=title,
                font=self.theme.FONTS['title'],
                bg=self.theme.colors['header_bg'],
                fg=self.theme.colors['header_fg'],
                anchor='w'
            )
            self.title_label.pack(side='left', padx=15, pady=10)
        
        # Content area
        self.content = tk.Frame(self, bg=self.theme.colors['card_bg'])
        self.content.pack(fill='both', expand=True, padx=15, pady=15)


class ModernTreeview(ttk.Treeview):
    """Professional treeview with dark mode styling"""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.theme = DarkTheme()
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            "Modern.Treeview",
            background=self.theme.colors['bg_tertiary'],
            foreground=self.theme.colors['text_primary'],
            fieldbackground=self.theme.colors['bg_tertiary'],
            rowheight=30,
            font=self.theme.FONTS['body']
        )
        style.configure(
            "Modern.Treeview.Heading",
            background=self.theme.colors['header_bg'],
            foreground=self.theme.colors['header_fg'],
            relief="flat",
            font=self.theme.FONTS['button']
        )
        style.map(
            "Modern.Treeview",
            background=[('selected', self.theme.colors['selected'])]
        )
        style.map(
            "Modern.Treeview.Heading",
            background=[('active', self.theme.colors['hover'])]
        )
        
        self.configure(style="Modern.Treeview")


# ==================== INVOICE GENERATOR ====================

class InvoiceGenerator:
    """Generate professional PDF invoices"""
    
    def __init__(self):
        self.theme = DarkTheme()
        self.company_name = "ProAuto Repair Shop"
        self.company_address = "123 Auto Lane"
        self.company_city = "Motor City, MC 12345"
        self.company_phone = "(555) 555-0123"
        self.company_email = "billing@proauto.com"
        self.tax_rate = 0.08  # 8% tax rate
        
    def generate_invoice(self, ro_data, customer_data, vehicle_data, items_data, labor_data):
        """Generate a PDF invoice for a repair order"""
        # Create a temporary file for the invoice
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        filename = temp_file.name
        temp_file.close()
        
        # Create the PDF document
        doc = SimpleDocTemplate(filename, pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = styles['Heading1']
        title_style.textColor = colors.HexColor(self.theme.colors['secondary'][1:])
        
        heading_style = styles['Heading2']
        normal_style = styles['Normal']
        
        # Custom styles
        company_style = ParagraphStyle(
            'CompanyStyle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor(self.theme.colors['text_secondary'][1:]),
            alignment=1  # Center alignment
        )
        
        # Company Header
        elements.append(Paragraph(self.company_name, title_style))
        elements.append(Paragraph(self.company_address, company_style))
        elements.append(Paragraph(self.company_city, company_style))
        elements.append(Paragraph(f"Phone: {self.company_phone} | Email: {self.company_email}", company_style))
        elements.append(Spacer(1, 0.25*inch))
        
        # Invoice Title
        invoice_title = f"INVOICE #{ro_data['ro_number']}"
        elements.append(Paragraph(invoice_title, heading_style))
        elements.append(Paragraph(f"Date: {datetime.datetime.now().strftime('%B %d, %Y')}", normal_style))
        elements.append(Spacer(1, 0.25*inch))
        
        # Customer Information
        customer_info = [
            ["Bill To:", f"{customer_data['first_name']} {customer_data['last_name']}"],
            ["Address:", customer_data['address']],
            ["City/State/Zip:", f"{customer_data['city']}, {customer_data['state']} {customer_data['zip_code']}"],
            ["Phone:", customer_data['phone']],
            ["Email:", customer_data['email']],
            ["Vehicle:", f"{vehicle_data['year']} {vehicle_data['make']} {vehicle_data['model']}"],
            ["VIN:", vehicle_data['vin']],
            ["License Plate:", vehicle_data['license_plate']],
            ["Mileage:", str(vehicle_data['mileage'])],
        ]
        
        customer_table = Table(customer_info, colWidths=[1.5*inch, 4*inch])
        customer_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor(self.theme.colors['secondary'][1:])),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor(self.theme.colors['text_primary'][1:])),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(customer_table)
        elements.append(Spacer(1, 0.25*inch))
        
        # Parts and Labor Table
        elements.append(Paragraph("Service Details:", heading_style))
        elements.append(Spacer(1, 0.1*inch))
        
        # Prepare table data
        table_data = [['Description', 'Qty', 'Unit Price', 'Total']]
        
        # Add labor items
        for labor in labor_data:
            table_data.append([
                f"Labor: {labor['description']}",
                f"{labor['hours']} hrs",
                f"₱{labor['rate']:.2f}/hr",
                f"₱{labor['total']:.2f}"
            ])
        
        # Add parts items
        for item in items_data:
            table_data.append([
                f"Part: {item['description']}",
                str(item['quantity']),
                f"₱{item['unit_price']:.2f}",
                f"₱{item['total']:.2f}"
            ])
        
        # Add subtotal, tax, and total
        subtotal = sum(item['total'] for item in items_data) + sum(labor['total'] for labor in labor_data)
        tax = subtotal * self.tax_rate
        total = subtotal + tax
        
        table_data.append(['', '', 'Subtotal:', f"₱{subtotal:.2f}"])
        table_data.append(['', '', f'Tax ({self.tax_rate*100:.1f}%):', f"₱{tax:.2f}"])
        table_data.append(['', '', 'TOTAL:', f"₱{total:.2f}"])
        
        # Create the table
        service_table = Table(table_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
        service_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -4), 1, colors.HexColor(self.theme.colors['border'][1:])),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(self.theme.colors['header_bg'][1:])),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor(self.theme.colors['header_fg'][1:])),
            ('TEXTCOLOR', (2, -3), (-1, -1), colors.HexColor(self.theme.colors['secondary'][1:])),
            ('FONTWEIGHT', (2, -3), (-1, -1), 'BOLD'),
            ('FONTSIZE', (2, -1), (-1, -1), 12),
            ('BACKGROUND', (2, -1), (-1, -1), colors.HexColor(self.theme.colors['hover'][1:])),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(service_table)
        elements.append(Spacer(1, 0.25*inch))
        
        # Payment Terms
        elements.append(Paragraph("Payment Terms:", heading_style))
        elements.append(Paragraph("Payment is due upon receipt. Thank you for your business!", normal_style))
        elements.append(Spacer(1, 0.25*inch))
        
        # Footer
        footer_text = "Thank you for choosing ProAuto Repair Shop!"
        elements.append(Paragraph(footer_text, company_style))
        
        # Build PDF
        doc.build(elements)
        
        return filename
    
    def print_invoice(self, filename):
        """Print or open the invoice PDF"""
        # Open the PDF with the default viewer
        webbrowser.open(filename)
        return filename


# ==================== DATABASE MANAGER ====================

class DatabaseManager:
    """Handles all database operations with enhanced features"""
    
    def __init__(self, db_path="autoshop.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database with all required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables (same as before)
        cursor.executescript('''
            -- Users table
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                employee_id TEXT UNIQUE NOT NULL,
                hourly_rate REAL DEFAULT 0,
                active INTEGER DEFAULT 1,
                created_date TEXT NOT NULL,
                last_login TEXT
            );
            
            -- Customers table
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT,
                city TEXT,
                state TEXT,
                zip_code TEXT,
                created_date TEXT NOT NULL,
                notes TEXT,
                total_visits INTEGER DEFAULT 0,
                total_spent REAL DEFAULT 0
            );
            
            -- Vehicles table
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                vin TEXT UNIQUE,
                year INTEGER NOT NULL,
                make TEXT NOT NULL,
                model TEXT NOT NULL,
                trim TEXT,
                license_plate TEXT,
                color TEXT,
                mileage INTEGER DEFAULT 0,
                last_service_date TEXT,
                next_service_date TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers (id)
            );
            
            -- Parts inventory table
            CREATE TABLE IF NOT EXISTS parts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                part_number TEXT UNIQUE NOT NULL,
                description TEXT NOT NULL,
                quantity INTEGER DEFAULT 0,
                cost REAL NOT NULL,
                retail_price REAL NOT NULL,
                source TEXT NOT NULL,
                location TEXT,
                minimum_stock INTEGER DEFAULT 5,
                last_ordered TEXT,
                category TEXT
            );
            
            -- Repair orders table
            CREATE TABLE IF NOT EXISTS repair_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ro_number TEXT UNIQUE NOT NULL,
                customer_id INTEGER NOT NULL,
                vehicle_id INTEGER NOT NULL,
                status TEXT NOT NULL,
                created_date TEXT NOT NULL,
                promised_date TEXT,
                completed_date TEXT,
                service_writer_id INTEGER NOT NULL,
                technician_id INTEGER,
                complaint TEXT,
                notes TEXT,
                subtotal REAL DEFAULT 0,
                tax REAL DEFAULT 0,
                total REAL DEFAULT 0,
                FOREIGN KEY (customer_id) REFERENCES customers (id),
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id),
                FOREIGN KEY (service_writer_id) REFERENCES users (id),
                FOREIGN KEY (technician_id) REFERENCES users (id)
            );
            
            -- RO Parts junction table
            CREATE TABLE IF NOT EXISTS ro_parts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ro_id INTEGER NOT NULL,
                part_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                sold_price REAL NOT NULL,
                FOREIGN KEY (ro_id) REFERENCES repair_orders (id),
                FOREIGN KEY (part_id) REFERENCES parts (id)
            );
            
            -- RO Labor table
            CREATE TABLE IF NOT EXISTS ro_labor (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ro_id INTEGER NOT NULL,
                description TEXT NOT NULL,
                labor_time REAL NOT NULL,
                labor_rate REAL NOT NULL,
                technician_id INTEGER,
                FOREIGN KEY (ro_id) REFERENCES repair_orders (id),
                FOREIGN KEY (technician_id) REFERENCES users (id)
            );
            
            -- Invoices table (new)
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE NOT NULL,
                ro_id INTEGER NOT NULL,
                created_date TEXT NOT NULL,
                due_date TEXT NOT NULL,
                subtotal REAL DEFAULT 0,
                tax REAL DEFAULT 0,
                total REAL DEFAULT 0,
                paid INTEGER DEFAULT 0,
                paid_date TEXT,
                pdf_path TEXT,
                FOREIGN KEY (ro_id) REFERENCES repair_orders (id)
            );
        ''')
        
        # Create default admin user if no users exist
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            # Create hash for default password "admin123"
            default_password = hashlib.sha256("admin123".encode()).hexdigest()
            
            # Create admin user
            cursor.execute('''
                INSERT INTO users (
                    username, password_hash, role, first_name, last_name, 
                    employee_id, hourly_rate, active, created_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'admin', 
                default_password, 
                UserRole.ADMIN.value, 
                'System', 
                'Administrator', 
                'ADMIN001', 
                0.0, 
                1, 
                datetime.datetime.now().isoformat()
            ))
            
            # Create sample manager user
            manager_password = hashlib.sha256("manager123".encode()).hexdigest()
            cursor.execute('''
                INSERT INTO users (
                    username, password_hash, role, first_name, last_name, 
                    employee_id, hourly_rate, active, created_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'manager', 
                manager_password, 
                UserRole.MANAGER.value, 
                'John', 
                'Smith', 
                'MGR001', 
                35.0, 
                1, 
                datetime.datetime.now().isoformat()
            ))
            
            # Create sample technician user
            tech_password = hashlib.sha256("tech123".encode()).hexdigest()
            cursor.execute('''
                INSERT INTO users (
                    username, password_hash, role, first_name, last_name, 
                    employee_id, hourly_rate, active, created_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'tech', 
                tech_password, 
                UserRole.TECHNICIAN.value, 
                'Mike', 
                'Johnson', 
                'TECH001', 
                28.50, 
                1, 
                datetime.datetime.now().isoformat()
            ))
            
            # Create sample customers with more data for invoicing
            cursor.execute('''
                INSERT INTO customers (
                    first_name, last_name, phone, email, address, city, state, 
                    zip_code, created_date, total_visits, total_spent
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'Robert', 'Johnson', '555-0101', 'robert.j@email.com', 
                '123 Main St', 'Anytown', 'CA', '90210',
                datetime.datetime.now().isoformat(), 3, 1250.75
            ))
            
            cursor.execute('''
                INSERT INTO customers (
                    first_name, last_name, phone, email, address, city, state, 
                    zip_code, created_date, total_visits, total_spent
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'Sarah', 'Williams', '555-0102', 'sarah.w@email.com', 
                '456 Oak Ave', 'Anytown', 'CA', '90211',
                datetime.datetime.now().isoformat(), 1, 450.00
            ))
            
            # Create sample vehicles
            cursor.execute('''
                INSERT INTO vehicles (
                    customer_id, vin, year, make, model, trim, license_plate, 
                    color, mileage, last_service_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                1, '1HGCM82633A123456', 2020, 'Honda', 'Accord', 'EX-L', 
                'ABC123', 'Silver', 45000, '2024-01-15'
            ))
            
            cursor.execute('''
                INSERT INTO vehicles (
                    customer_id, vin, year, make, model, trim, license_plate, 
                    color, mileage, last_service_date
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                1, '5YJSA1E26MF123456', 2021, 'Tesla', 'Model 3', 'Long Range', 
                'XYZ789', 'White', 28000, '2024-02-01'
            ))
            
            # Create sample parts
            cursor.execute('''
                INSERT INTO parts (
                    part_number, description, quantity, cost, retail_price, 
                    source, location, minimum_stock, category
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'OIL-001', 'Synthetic Oil Filter', 25, 4.50, 8.99,
                PartSource.NAPA.value, 'A-12', 10, 'Filters'
            ))
            
            cursor.execute('''
                INSERT INTO parts (
                    part_number, description, quantity, cost, retail_price, 
                    source, location, minimum_stock, category
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'BRK-101', 'Ceramic Brake Pads - Front', 8, 35.00, 59.99,
                PartSource.AUTOZONE.value, 'B-03', 5, 'Brakes'
            ))
            
            cursor.execute('''
                INSERT INTO parts (
                    part_number, description, quantity, cost, retail_price, 
                    source, location, minimum_stock, category
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'FLT-001', 'Engine Air Filter', 15, 12.00, 24.99,
                PartSource.OREILLY.value, 'A-15', 8, 'Filters'
            ))
            
            # Create sample repair orders with more details for invoicing
            cursor.execute('''
                INSERT INTO repair_orders (
                    ro_number, customer_id, vehicle_id, status, created_date,
                    promised_date, service_writer_id, technician_id, complaint,
                    subtotal, tax, total
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'RO-20240213-001', 1, 1, RepairOrderStatus.IN_PROGRESS.value,
                '2024-02-13T09:30:00', '2024-02-14', 2, 3,
                'Oil change and tire rotation', 65.99, 5.28, 71.27
            ))
            
            # Add sample parts to this RO
            ro_id = cursor.lastrowid
            cursor.execute('''
                INSERT INTO ro_parts (ro_id, part_id, quantity, sold_price)
                VALUES (?, ?, ?, ?)
            ''', (ro_id, 1, 1, 8.99))
            
            # Add sample labor to this RO
            cursor.execute('''
                INSERT INTO ro_labor (ro_id, description, labor_time, labor_rate, technician_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (ro_id, 'Oil Change Service', 0.5, 95.00, 3))
            
            cursor.execute('''
                INSERT INTO ro_labor (ro_id, description, labor_time, labor_rate, technician_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (ro_id, 'Tire Rotation', 0.3, 95.00, 3))
            
            # Second repair order (completed)
            cursor.execute('''
                INSERT INTO repair_orders (
                    ro_number, customer_id, vehicle_id, status, created_date,
                    completed_date, service_writer_id, technician_id, complaint,
                    subtotal, tax, total
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                'RO-20240212-002', 2, 2, RepairOrderStatus.COMPLETED.value,
                '2024-02-12T14:15:00', '2024-02-12T16:30:00', 2, 3,
                'Brake inspection and front brake replacement', 450.00, 36.00, 486.00
            ))
            
            ro_id2 = cursor.lastrowid
            
            # Add parts to this RO
            cursor.execute('''
                INSERT INTO ro_parts (ro_id, part_id, quantity, sold_price)
                VALUES (?, ?, ?, ?)
            ''', (ro_id2, 2, 2, 59.99))
            
            # Add labor to this RO
            cursor.execute('''
                INSERT INTO ro_labor (ro_id, description, labor_time, labor_rate, technician_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (ro_id2, 'Brake Inspection', 0.5, 95.00, 3))
            
            cursor.execute('''
                INSERT INTO ro_labor (ro_id, description, labor_time, labor_rate, technician_id)
                VALUES (?, ?, ?, ?, ?)
            ''', (ro_id2, 'Front Brake Replacement', 1.5, 95.00, 3))
            
            # Create an invoice for the completed RO
            due_date = (datetime.datetime.now() + datetime.timedelta(days=15)).isoformat()
            cursor.execute('''
                INSERT INTO invoices (
                    invoice_number, ro_id, created_date, due_date, 
                    subtotal, tax, total, paid
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                f'INV-{datetime.datetime.now().strftime("%Y%m%d")}-001',
                ro_id2,
                '2024-02-12T17:00:00',
                due_date,
                450.00, 36.00, 486.00,
                0
            ))
        
        conn.commit()
        conn.close()
    
    def get_dashboard_stats(self):
        """Get statistics for dashboard"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Open ROs
        cursor.execute("SELECT COUNT(*) FROM repair_orders WHERE status NOT IN ('✅ Completed', '💰 Invoiced')")
        stats['open_ros'] = cursor.fetchone()[0]
        
        # Today's appointments
        cursor.execute("SELECT COUNT(*) FROM repair_orders WHERE date(created_date) = date('now')")
        stats['today_appointments'] = cursor.fetchone()[0]
        
        # Low stock items
        cursor.execute("SELECT COUNT(*) FROM parts WHERE quantity <= minimum_stock")
        stats['low_stock'] = cursor.fetchone()[0]
        
        # Today's revenue
        cursor.execute("SELECT SUM(total) FROM repair_orders WHERE date(completed_date) = date('now')")
        stats['today_revenue'] = cursor.fetchone()[0] or 0
        
        # Total customers
        cursor.execute("SELECT COUNT(*) FROM customers")
        stats['total_customers'] = cursor.fetchone()[0]
        
        # Total vehicles
        cursor.execute("SELECT COUNT(*) FROM vehicles")
        stats['total_vehicles'] = cursor.fetchone()[0]
        
        # Unpaid invoices
        cursor.execute("SELECT COUNT(*) FROM invoices WHERE paid = 0")
        stats['unpaid_invoices'] = cursor.fetchone()[0]
        
        # Month to date revenue
        cursor.execute('''
            SELECT SUM(total) FROM repair_orders 
            WHERE strftime('%Y-%m', completed_date) = strftime('%Y-%m', 'now')
        ''')
        stats['month_revenue'] = cursor.fetchone()[0] or 0
        
        conn.close()
        return stats
    
    def authenticate_user(self, username, password):
        """Authenticate user login with password hashing"""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, username, role, first_name, last_name, employee_id, hourly_rate
            FROM users WHERE username = ? AND password_hash = ? AND active = 1
        ''', (username, password_hash))
        user_data = cursor.fetchone()
        
        if user_data:
            cursor.execute('''
                UPDATE users SET last_login = ? WHERE id = ?
            ''', (datetime.datetime.now().isoformat(), user_data[0]))
            conn.commit()
        
        conn.close()
        
        if user_data:
            return {
                'id': user_data[0],
                'username': user_data[1],
                'role': user_data[2],
                'first_name': user_data[3],
                'last_name': user_data[4],
                'employee_id': user_data[5],
                'hourly_rate': user_data[6]
            }
        return None
    
    def get_customers(self):
        """Get all customers"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.*, COUNT(v.id) as vehicle_count 
            FROM customers c 
            LEFT JOIN vehicles v ON c.id = v.customer_id 
            GROUP BY c.id 
            ORDER BY c.last_name, c.first_name
        ''')
        customers = cursor.fetchall()
        conn.close()
        return customers
    
    def get_parts(self):
        """Get all parts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM parts ORDER BY part_number')
        parts = cursor.fetchall()
        conn.close()
        return parts
    
    def get_repair_orders(self):
        """Get all repair orders with detailed info"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ro.*, 
                   c.first_name || ' ' || c.last_name as customer_name,
                   v.year || ' ' || v.make || ' ' || v.model as vehicle_info,
                   c.phone as customer_phone,
                   c.email as customer_email
            FROM repair_orders ro
            JOIN customers c ON ro.customer_id = c.id
            JOIN vehicles v ON ro.vehicle_id = v.id
            ORDER BY ro.created_date DESC
        ''')
        ros = cursor.fetchall()
        conn.close()
        return ros
    
    def get_invoices(self):
        """Get all invoices"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT i.*, ro.ro_number, 
                   c.first_name || ' ' || c.last_name as customer_name
            FROM invoices i
            JOIN repair_orders ro ON i.ro_id = ro.id
            JOIN customers c ON ro.customer_id = c.id
            ORDER BY i.created_date DESC
        ''')
        invoices = cursor.fetchall()
        conn.close()
        return invoices
    
    def get_ro_details(self, ro_id):
        """Get detailed repair order information for invoicing"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get RO basic info
        cursor.execute('''
            SELECT ro.*, 
                   c.first_name, c.last_name, c.phone, c.email, c.address, c.city, c.state, c.zip_code,
                   v.year, v.make, v.model, v.vin, v.license_plate, v.mileage
            FROM repair_orders ro
            JOIN customers c ON ro.customer_id = c.id
            JOIN vehicles v ON ro.vehicle_id = v.id
            WHERE ro.id = ?
        ''', (ro_id,))
        ro_info = cursor.fetchone()
        
        if not ro_info:
            conn.close()
            return None
        
        # Get parts used
        cursor.execute('''
            SELECT p.description, rp.quantity, rp.sold_price, (rp.quantity * rp.sold_price) as total
            FROM ro_parts rp
            JOIN parts p ON rp.part_id = p.id
            WHERE rp.ro_id = ?
        ''', (ro_id,))
        parts = cursor.fetchall()
        
        # Get labor
        cursor.execute('''
            SELECT description, labor_time, labor_rate, (labor_time * labor_rate) as total
            FROM ro_labor
            WHERE ro_id = ?
        ''', (ro_id,))
        labor = cursor.fetchall()
        
        conn.close()
        
        return {
            'ro_info': ro_info,
            'parts': parts,
            'labor': labor
        }
    
    def add_customer(self, data):
        """Add a new customer"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO customers (first_name, last_name, phone, email, address, city, state, zip_code, created_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (data['first_name'], data['last_name'], data['phone'], data['email'],
              data['address'], data['city'], data['state'], data['zip_code'],
              datetime.datetime.now().isoformat()))
        conn.commit()
        customer_id = cursor.lastrowid
        conn.close()
        return customer_id
    
    def create_invoice(self, ro_id, invoice_data):
        """Create a new invoice in the database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        invoice_number = f"INV-{datetime.datetime.now().strftime('%Y%m%d')}-{ro_id:04d}"
        
        cursor.execute('''
            INSERT INTO invoices (
                invoice_number, ro_id, created_date, due_date, 
                subtotal, tax, total, paid, pdf_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            invoice_number,
            ro_id,
            datetime.datetime.now().isoformat(),
            invoice_data['due_date'],
            invoice_data['subtotal'],
            invoice_data['tax'],
            invoice_data['total'],
            0,
            invoice_data.get('pdf_path', '')
        ))
        
        # Update RO status to Invoiced
        cursor.execute('''
            UPDATE repair_orders SET status = ? WHERE id = ?
        ''', (RepairOrderStatus.INVOICED.value, ro_id))
        
        conn.commit()
        invoice_id = cursor.lastrowid
        conn.close()
        
        return invoice_id, invoice_number


# ==================== MAIN APPLICATION ====================

class AutoShopApp:
    """Main Application with Professional GUI - Dark Mode"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ProAuto Shop Management System - Professional Edition [DARK MODE]")
        self.root.geometry("1400x800")
        self.root.minsize(1200, 700)
        
        # Initialize dark theme
        self.theme = DarkTheme()
        
        # Initialize database and invoice generator
        self.db = DatabaseManager()
        self.invoice_gen = InvoiceGenerator()
        self.current_user = None
        
        # Configure window
        self.root.configure(bg=self.theme.colors['bg_primary'])
        
        # Set window icon (optional - you can add an icon file)
        # self.root.iconbitmap('icon.ico')
        
        # Center window
        self.center_window()
        
        # Start with login screen
        self.show_login()
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    # ==================== LOGIN SCREEN ====================
    
    def show_login(self):
        """Display professional login screen - Dark Mode"""
        self.clear_window()
        self.root.configure(bg=self.theme.colors['bg_primary'])
        
        # Main container
        main_container = tk.Frame(self.root, bg=self.theme.colors['bg_primary'])
        main_container.pack(expand=True, fill='both')
        
        # Center content
        center_frame = tk.Frame(main_container, bg=self.theme.colors['bg_primary'])
        center_frame.place(relx=0.5, rely=0.5, anchor='center')
        
        # Logo/Title
        title_label = tk.Label(
            center_frame,
            text="🚗 ProAuto F2M",
            font=('Segoe UI', 40, 'bold'),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['secondary']
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            center_frame,
            text="Professional Repair Shop Management System [DARK MODE]",
            font=('Segoe UI', 14),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_secondary']
        )
        subtitle_label.pack(pady=(0, 30))
        
        # Login card
        login_card = tk.Frame(
            center_frame,
            bg=self.theme.colors['card_bg'],
            highlightbackground=self.theme.colors['border'],
            highlightthickness=1,
            bd=0,
            width=400,
            height=450
        )
        login_card.pack(pady=20)
        login_card.pack_propagate(False)
        
        # Login form
        form_frame = tk.Frame(login_card, bg=self.theme.colors['card_bg'], padx=40, pady=40)
        form_frame.pack(fill='both', expand=True)
        
        # Username
        username_entry = ModernEntry(
            form_frame,
            label='Username',
            placeholder='Enter your username'
        )
        username_entry.pack(fill='x', pady=(0, 20))
        
        # Password
        password_entry = ModernEntry(
            form_frame,
            label='Password',
            placeholder='Enter your password',
            show='•'
        )
        password_entry.pack(fill='x', pady=(0, 30))
        
        # Login button
        def do_login():
            username_entry._clear_placeholder()
            password_entry._clear_placeholder()
            
            username = username_entry.get().strip()
            password = password_entry.get()
            
            if not username:
                messagebox.showerror(
                    "Login Failed",
                    "Please enter your username."
                )
                return
            
            if not password:
                messagebox.showerror(
                    "Login Failed",
                    "Please enter your password."
                )
                return
            
            user = self.db.authenticate_user(username, password)
            if user:
                self.current_user = user
                self.show_main_menu()
            else:
                messagebox.showerror(
                    "Login Failed",
                    "Invalid username or password.\n\nDefault logins:\nadmin / admin123\nmanager / manager123\ntech / tech123"
                )
        
        def on_enter(event):
            do_login()
        
        username_entry.entry.bind('<Return>', on_enter)
        password_entry.entry.bind('<Return>', on_enter)
        
        login_btn = tk.Button(
            form_frame,
            text='LOGIN',
            command=do_login
        )
        self.theme.style_button(login_btn, 'primary')
        login_btn.pack(fill='x', pady=(0, 20))
        
        # Demo credentials
        demo_frame = tk.Frame(form_frame, bg=self.theme.colors['card_bg'])
        demo_frame.pack(fill='x')
        
        demo_label = tk.Label(
            demo_frame,
            text="Demo Credentials:",
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary']
        )
        demo_label.pack()
        
        demo_text = tk.Label(
            demo_frame,
            text="admin / admin123\nmanager / manager123\ntech / tech123",
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_light'],
            justify='center'
        )
        demo_text.pack()
        
        # Quick fill buttons
        def fill_admin():
            username_entry.set('admin')
            password_entry.set('admin123')
            username_entry._clear_placeholder()
            password_entry._clear_placeholder()
        
        def fill_manager():
            username_entry.set('manager')
            password_entry.set('manager123')
            username_entry._clear_placeholder()
            password_entry._clear_placeholder()
        
        def fill_tech():
            username_entry.set('tech')
            password_entry.set('tech123')
            username_entry._clear_placeholder()
            password_entry._clear_placeholder()
        
        quick_frame = tk.Frame(form_frame, bg=self.theme.colors['card_bg'])
        quick_frame.pack(fill='x', pady=10)
        
        admin_btn = tk.Button(quick_frame, text='Admin', command=fill_admin, 
                              font=self.theme.FONTS['small'], bg=self.theme.colors['secondary'], 
                              fg='white', bd=0, padx=10, pady=5, cursor='hand2')
        admin_btn.pack(side='left', padx=2, expand=True, fill='x')
        
        manager_btn = tk.Button(quick_frame, text='Manager', command=fill_manager,
                               font=self.theme.FONTS['small'], bg=self.theme.colors['info'], 
                               fg='white', bd=0, padx=10, pady=5, cursor='hand2')
        manager_btn.pack(side='left', padx=2, expand=True, fill='x')
        
        tech_btn = tk.Button(quick_frame, text='Tech', command=fill_tech,
                            font=self.theme.FONTS['small'], bg=self.theme.colors['success'], 
                            fg='white', bd=0, padx=10, pady=5, cursor='hand2')
        tech_btn.pack(side='left', padx=2, expand=True, fill='x')
        
        # Database info
        info_frame = tk.Frame(login_card, bg=self.theme.colors['card_bg'])
        info_frame.pack(side='bottom', fill='x', padx=20, pady=(0, 20))
        
        db_label = tk.Label(
            info_frame,
            text=f"📁 Database: {self.db.db_path}",
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_light']
        )
        db_label.pack()
    
    # ==================== MAIN MENU ====================
    
    def show_main_menu(self):
        """Display professional main menu - Dark Mode"""
        self.clear_window()
        self.root.configure(bg=self.theme.colors['bg_primary'])
        
        # Create menu bar
        self.create_menu_bar()
        
        # Main content area
        main_content = tk.Frame(self.root, bg=self.theme.colors['bg_primary'])
        main_content.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Header
        header_frame = tk.Frame(main_content, bg=self.theme.colors['bg_primary'])
        header_frame.pack(fill='x', pady=(0, 20))
        
        # Welcome message
        welcome_text = f"Welcome back, {self.current_user['first_name']} {self.current_user['last_name']}!"
        welcome_label = tk.Label(
            header_frame,
            text=welcome_text,
            font=('Segoe UI', 18, 'bold'),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_primary'],
            anchor='w'
        )
        welcome_label.pack(side='left')
        
        # Date and time
        time_label = tk.Label(
            header_frame,
            text=datetime.datetime.now().strftime("%A, %B %d, %Y"),
            font=('Segoe UI', 12),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_secondary']
        )
        time_label.pack(side='right')
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_content)
        self.notebook.pack(fill='both', expand=True)
        
        # Configure notebook style for dark mode
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook', background=self.theme.colors['bg_primary'], borderwidth=0)
        style.configure('TNotebook.Tab', 
                       background=self.theme.colors['bg_secondary'],
                       foreground=self.theme.colors['text_secondary'],
                       padding=[10, 5],
                       font=self.theme.FONTS['body'])
        style.map('TNotebook.Tab', 
                 background=[('selected', self.theme.colors['secondary'])],
                 foreground=[('selected', 'white')])
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_customers_tab()
        self.create_repair_orders_tab()
        self.create_inventory_tab()
        self.create_invoices_tab()  # New invoices tab
        self.create_reports_tab()
        
        # Status bar
        self.create_status_bar()
    
    def create_menu_bar(self):
        """Create professional menu bar - Dark Mode"""
        menubar = tk.Menu(self.root, bg=self.theme.colors['bg_secondary'], 
                          fg=self.theme.colors['text_primary'],
                          activebackground=self.theme.colors['hover'],
                          activeforeground=self.theme.colors['text_primary'])
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.colors['bg_secondary'],
                           fg=self.theme.colors['text_primary'],
                           activebackground=self.theme.colors['hover'])
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Repair Order", command=self.new_repair_order)
        file_menu.add_command(label="New Customer", command=self.new_customer)
        file_menu.add_separator()
        file_menu.add_command(label="Create Invoice", command=self.create_invoice_dialog)
        file_menu.add_command(label="Print Invoice", command=self.print_invoice_dialog)
        file_menu.add_separator()
        file_menu.add_command(label="Backup Database", command=self.backup_database)
        file_menu.add_separator()
        file_menu.add_command(label="Logout", command=self.show_login)
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Invoicing menu (new)
        invoice_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.colors['bg_secondary'],
                              fg=self.theme.colors['text_primary'],
                              activebackground=self.theme.colors['hover'])
        menubar.add_cascade(label="Invoicing", menu=invoice_menu)
        invoice_menu.add_command(label="View All Invoices", command=self.show_invoices_tab)
        invoice_menu.add_command(label="Create New Invoice", command=self.create_invoice_dialog)
        invoice_menu.add_command(label="Print Invoice", command=self.print_invoice_dialog)
        invoice_menu.add_separator()
        invoice_menu.add_command(label="Invoice Settings", command=self.invoice_settings)
        
        # Reports menu
        reports_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.colors['bg_secondary'],
                              fg=self.theme.colors['text_primary'],
                              activebackground=self.theme.colors['hover'])
        menubar.add_cascade(label="Reports", menu=reports_menu)
        reports_menu.add_command(label="Sales Report", command=self.show_sales_report)
        reports_menu.add_command(label="Inventory Report", command=self.show_inventory_report)
        reports_menu.add_command(label="Customer Report", command=self.show_customer_report)
        reports_menu.add_command(label="Invoice Report", command=self.show_invoice_report)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0, bg=self.theme.colors['bg_secondary'],
                           fg=self.theme.colors['text_primary'],
                           activebackground=self.theme.colors['hover'])
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Documentation")
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_status_bar(self):
        """Create professional status bar - Dark Mode"""
        status_frame = tk.Frame(
            self.root,
            bg=self.theme.colors['header_bg'],
            height=30
        )
        status_frame.pack(fill='x', side='bottom')
        status_frame.pack_propagate(False)
        
        # User info
        user_text = f"👤 {self.current_user['first_name']} {self.current_user['last_name']} ({self.current_user['role']})"
        user_label = tk.Label(
            status_frame,
            text=user_text,
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['header_bg'],
            fg=self.theme.colors['text_secondary']
        )
        user_label.pack(side='left', padx=10)
        
        # Database status
        db_label = tk.Label(
            status_frame,
            text=f"💾 Database: {self.db.db_path}",
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['header_bg'],
            fg=self.theme.colors['text_secondary']
        )
        db_label.pack(side='left', padx=20)
        
        # Invoice ready status
        invoice_label = tk.Label(
            status_frame,
            text="🧾 Invoice Ready",
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['header_bg'],
            fg=self.theme.colors['success']
        )
        invoice_label.pack(side='right', padx=10)
        
        # Server status
        server_label = tk.Label(
            status_frame,
            text="🟢 Dark Mode Active",
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['header_bg'],
            fg=self.theme.colors['secondary']
        )
        server_label.pack(side='right', padx=10)
    
    # ==================== DASHBOARD TAB ====================
    
    def create_dashboard_tab(self):
        """Create professional dashboard with metrics and charts - Dark Mode"""
        dashboard = ttk.Frame(self.notebook)
        self.notebook.add(dashboard, text="📊 Dashboard")
        
        # Get stats
        stats = self.db.get_dashboard_stats()
        
        # Metrics cards
        cards_frame = tk.Frame(dashboard, bg=self.theme.colors['bg_primary'])
        cards_frame.pack(fill='x', pady=10)
        
        metrics = [
            ("Open Repair Orders", stats['open_ros'], "🔧", self.theme.colors['secondary']),
            ("Today's Appointments", stats['today_appointments'], "📅", self.theme.colors['success']),
            ("Low Stock Items", stats['low_stock'], "⚠️", self.theme.colors['warning']),
            ("Today's Revenue", f"₱{stats['today_revenue']:,.2f}", "💰", self.theme.colors['accent']),
            ("Unpaid Invoices", stats['unpaid_invoices'], "🧾", self.theme.colors['info']),
            ("Month Revenue", f"₱{stats['month_revenue']:,.2f}", "📈", self.theme.colors['secondary_light']),
        ]
        
        for i, (title, value, icon, color) in enumerate(metrics):
            card = self.create_metric_card(cards_frame, title, value, icon, color)
            row = i // 3
            col = i % 3
            card.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            cards_frame.grid_columnconfigure(col, weight=1)
        cards_frame.grid_rowconfigure(0, weight=1)
        cards_frame.grid_rowconfigure(1, weight=1)
        
        # Charts section
        charts_frame = tk.Frame(dashboard, bg=self.theme.colors['bg_primary'])
        charts_frame.pack(fill='both', expand=True, pady=10)
        
        # Left chart - Weekly Revenue
        chart1_frame = ModernCard(charts_frame, title="Weekly Revenue")
        chart1_frame.pack(side='left', fill='both', expand=True, padx=5)
        self.create_revenue_chart(chart1_frame.content)
        
        # Right chart - Invoice Status
        chart2_frame = ModernCard(charts_frame, title="Invoice Status")
        chart2_frame.pack(side='right', fill='both', expand=True, padx=5)
        self.create_invoice_chart(chart2_frame.content)
        
        # Recent activity
        activity_card = ModernCard(dashboard, title="Recent Activity")
        activity_card.pack(fill='both', expand=True, pady=10)
        self.create_activity_log(activity_card.content)
    
    def create_metric_card(self, parent, title, value, icon, color):
        """Create a professional metric card - Dark Mode"""
        card = tk.Frame(
            parent,
            bg=self.theme.colors['card_bg'],
            highlightbackground=self.theme.colors['border'],
            highlightthickness=1,
            bd=0,
            height=100
        )
        card.pack_propagate(False)
        
        # Content
        content = tk.Frame(card, bg=self.theme.colors['card_bg'])
        content.pack(expand=True, fill='both', padx=15, pady=15)
        
        # Left side - icon and title
        left = tk.Frame(content, bg=self.theme.colors['card_bg'])
        left.pack(side='left', fill='both', expand=True)
        
        icon_label = tk.Label(
            left,
            text=icon,
            font=('Segoe UI', 20),
            bg=self.theme.colors['card_bg'],
            fg=color
        )
        icon_label.pack(anchor='w')
        
        title_label = tk.Label(
            left,
            text=title,
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        )
        title_label.pack(anchor='w')
        
        # Right side - value
        value_label = tk.Label(
            content,
            text=str(value),
            font=('Segoe UI', 20, 'bold'),
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary']
        )
        value_label.pack(side='right')
        
        return card
    
    def create_revenue_chart(self, parent):
        """Create revenue chart using matplotlib - Dark Mode"""
        # Sample data
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        revenue = [1200, 1800, 1500, 2100, 1900, 2800, 2200]
        
        fig, ax = plt.subplots(figsize=(5, 3), facecolor=self.theme.colors['card_bg'])
        ax.set_facecolor(self.theme.colors['bg_tertiary'])
        
        bars = ax.bar(days, revenue, color=self.theme.colors['secondary'], alpha=0.8)
        ax.set_ylabel('Revenue (₱)', color=self.theme.colors['text_secondary'])
        ax.set_title('Daily Revenue', color=self.theme.colors['text_primary'])
        ax.tick_params(colors=self.theme.colors['text_secondary'])
        
        # Customize spines
        for spine in ax.spines.values():
            spine.set_color(self.theme.colors['border'])
        
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def create_invoice_chart(self, parent):
        """Create invoice status chart"""
        # Sample data
        statuses = ['Paid', 'Unpaid', 'Overdue']
        counts = [15, 8, 3]
        colors = [self.theme.colors['success'], 
                  self.theme.colors['warning'],
                  self.theme.colors['accent']]
        
        fig, ax = plt.subplots(figsize=(5, 3), facecolor=self.theme.colors['card_bg'])
        ax.set_facecolor(self.theme.colors['bg_tertiary'])
        
        wedges, texts, autotexts = ax.pie(counts, labels=statuses, autopct='%1.1f%%',
                                          colors=colors, textprops={'color': self.theme.colors['text_primary']})
        ax.set_title('Invoice Status', color=self.theme.colors['text_primary'])
        
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def create_activity_log(self, parent):
        """Create recent activity log - Dark Mode"""
        # Create treeview
        columns = ('Time', 'Activity', 'User', 'Status')
        tree = ModernTreeview(parent, columns=columns, show='headings', height=8)
        
        # Configure columns
        tree.heading('Time', text='Time')
        tree.heading('Activity', text='Activity')
        tree.heading('User', text='User')
        tree.heading('Status', text='Status')
        
        tree.column('Time', width=100)
        tree.column('Activity', width=300)
        tree.column('User', width=100)
        tree.column('Status', width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Sample data with invoice activities
        activities = [
            ('09:45 AM', 'New repair order created - RO-20240213-001', 'John S.', '✅ Completed'),
            ('10:15 AM', 'Invoice generated - INV-20240213-001', 'Sarah M.', '💰 Created'),
            ('11:30 AM', 'Payment received - INV-20240212-002', 'Mike T.', '✅ Paid'),
            ('01:45 PM', 'Invoice printed - INV-20240213-001', 'John S.', '🖨️ Printed'),
            ('02:20 PM', 'Low stock alert: Brake Pads', 'System', '⚠️ Alert'),
        ]
        
        for activity in activities:
            tree.insert('', 'end', values=activity)
        
        # Configure tag colors
        tree.tag_configure('paid', foreground=self.theme.colors['success'])
    
    # ==================== CUSTOMERS TAB ====================
    
    def create_customers_tab(self):
        """Create customers management tab - Dark Mode"""
        customers_frame = ttk.Frame(self.notebook)
        self.notebook.add(customers_frame, text="👥 Customers")
        
        # Toolbar
        toolbar = tk.Frame(customers_frame, bg=self.theme.colors['bg_primary'])
        toolbar.pack(fill='x', pady=10)
        
        # Search bar
        search_frame = tk.Frame(toolbar, bg=self.theme.colors['bg_primary'])
        search_frame.pack(side='left')
        
        search_entry = ModernEntry(search_frame, placeholder='Search customers...', width=30)
        search_entry.pack(side='left', padx=5)
        
        search_btn = tk.Button(search_frame, text='🔍 Search')
        self.theme.style_button(search_btn, 'primary')
        search_btn.pack(side='left')
        
        # Add customer button
        add_btn = tk.Button(toolbar, text='+ New Customer', command=self.new_customer)
        self.theme.style_button(add_btn, 'success')
        add_btn.pack(side='right')
        
        # Customers table
        table_frame = ModernCard(customers_frame, title="Customer Directory")
        table_frame.pack(fill='both', expand=True, pady=10)
        
        # Create treeview
        columns = ('ID', 'Name', 'Phone', 'Email', 'Vehicles', 'Created', 'Total Spent')
        tree = ModernTreeview(table_frame.content, columns=columns, show='headings', height=20)
        
        # Configure columns
        tree.heading('ID', text='ID')
        tree.heading('Name', text='Name')
        tree.heading('Phone', text='Phone')
        tree.heading('Email', text='Email')
        tree.heading('Vehicles', text='Vehicles')
        tree.heading('Created', text='Created')
        tree.heading('Total Spent', text='Total Spent')
        
        tree.column('ID', width=50)
        tree.column('Name', width=150)
        tree.column('Phone', width=120)
        tree.column('Email', width=150)
        tree.column('Vehicles', width=70)
        tree.column('Created', width=100)
        tree.column('Total Spent', width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame.content, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load customers
        self.load_customers(tree)
        
        # Add invoice button in context menu
        self.create_customer_context_menu(tree)
    
    def create_customer_context_menu(self, tree):
        """Create right-click context menu for customers"""
        menu = tk.Menu(tree, tearoff=0, bg=self.theme.colors['bg_secondary'],
                      fg=self.theme.colors['text_primary'])
        menu.add_command(label="Create Invoice", command=lambda: self.create_invoice_for_customer(tree))
        menu.add_command(label="View History", command=lambda: self.view_customer_history(tree))
        
        def show_menu(event):
            item = tree.identify_row(event.y)
            if item:
                tree.selection_set(item)
                menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', show_menu)
    
    def load_customers(self, tree):
        """Load customers into treeview"""
        for item in tree.get_children():
            tree.delete(item)
        
        customers = self.db.get_customers()
        
        for customer in customers:
            created = customer[10][:10] if customer[10] else ''
            name = f"{customer[1]} {customer[2]}"
            spent = f"₱{customer[12]:,.2f}" if customer[12] else '₱0.00'
            
            tree.insert('', 'end', values=(
                customer[0], name, customer[3], customer[4] or '',
                customer[13] or 0, created, spent
            ))
    
    # ==================== REPAIR ORDERS TAB ====================
    
    def create_repair_orders_tab(self):
        """Create repair orders management tab - Dark Mode"""
        ro_frame = ttk.Frame(self.notebook)
        self.notebook.add(ro_frame, text="🔧 Repair Orders")
        
        # Toolbar
        toolbar = tk.Frame(ro_frame, bg=self.theme.colors['bg_primary'])
        toolbar.pack(fill='x', pady=10)
        
        # Status filter
        filter_label = tk.Label(
            toolbar,
            text="Filter by Status:",
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_primary']
        )
        filter_label.pack(side='left', padx=5)
        
        status_filter = ttk.Combobox(
            toolbar,
            values=['All', 'Open', 'In Progress', 'Waiting Parts', 'Completed', 'Invoiced'],
            width=15,
            state='readonly'
        )
        status_filter.set('All')
        status_filter.pack(side='left', padx=5)
        
        # Apply filter button
        filter_btn = tk.Button(toolbar, text='Apply Filter')
        self.theme.style_button(filter_btn, 'secondary')
        filter_btn.pack(side='left', padx=5)
        
        # New RO button
        new_btn = tk.Button(toolbar, text='+ New Repair Order', command=self.new_repair_order)
        self.theme.style_button(new_btn, 'primary')
        new_btn.pack(side='right')
        
        # Create Invoice button
        invoice_btn = tk.Button(toolbar, text='💰 Create Invoice', command=self.create_invoice_dialog)
        self.theme.style_button(invoice_btn, 'success')
        invoice_btn.pack(side='right', padx=5)
        
        # RO table
        table_frame = ModernCard(ro_frame, title="Active Repair Orders")
        table_frame.pack(fill='both', expand=True, pady=10)
        
        # Create treeview
        columns = ('RO #', 'Customer', 'Vehicle', 'Status', 'Created', 'Total', 'Invoice')
        tree = ModernTreeview(table_frame.content, columns=columns, show='headings', height=20)
        
        # Configure columns
        tree.heading('RO #', text='RO #')
        tree.heading('Customer', text='Customer')
        tree.heading('Vehicle', text='Vehicle')
        tree.heading('Status', text='Status')
        tree.heading('Created', text='Created')
        tree.heading('Total', text='Total')
        tree.heading('Invoice', text='Invoice')
        
        tree.column('RO #', width=120)
        tree.column('Customer', width=150)
        tree.column('Vehicle', width=150)
        tree.column('Status', width=120)
        tree.column('Created', width=100)
        tree.column('Total', width=100)
        tree.column('Invoice', width=80)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame.content, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load repair orders
        self.load_repair_orders(tree)
        
        # Add context menu for invoicing
        self.create_ro_context_menu(tree)
    
    def create_ro_context_menu(self, tree):
        """Create right-click context menu for repair orders"""
        menu = tk.Menu(tree, tearoff=0, bg=self.theme.colors['bg_secondary'],
                      fg=self.theme.colors['text_primary'])
        menu.add_command(label="Create Invoice", command=lambda: self.create_invoice_from_ro(tree))
        menu.add_command(label="Print Invoice", command=lambda: self.print_invoice_from_ro(tree))
        menu.add_separator()
        menu.add_command(label="Mark Completed", command=lambda: self.mark_ro_completed(tree))
        menu.add_command(label="View Details", command=lambda: self.view_ro_details(tree))
        
        def show_menu(event):
            item = tree.identify_row(event.y)
            if item:
                tree.selection_set(item)
                menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', show_menu)
    
    def load_repair_orders(self, tree):
        """Load repair orders into treeview"""
        for item in tree.get_children():
            tree.delete(item)
        
        ros = self.db.get_repair_orders()
        
        for ro in ros:
            created = ro[5][:10] if ro[5] else ''
            total = f"₱{ro[12]:,.2f}" if ro[12] else '₱0.00'
            status = ro[4]
            
            # Check if invoice exists (simplified - in real app would query invoices table)
            invoice_status = "✅" if ro[4] == RepairOrderStatus.INVOICED.value else "❌"
            
            tree.insert('', 'end', values=(
                ro[1], ro[13], ro[14], status, created, total, invoice_status
            ))
    
    # ==================== INVOICES TAB (NEW) ====================
    
    def create_invoices_tab(self):
        """Create invoices management tab"""
        inv_frame = ttk.Frame(self.notebook)
        self.notebook.add(inv_frame, text="💰 Invoices")
        
        # Toolbar
        toolbar = tk.Frame(inv_frame, bg=self.theme.colors['bg_primary'])
        toolbar.pack(fill='x', pady=10)
        
        # Filter by status
        filter_label = tk.Label(
            toolbar,
            text="Show:",
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_primary']
        )
        filter_label.pack(side='left', padx=5)
        
        status_filter = ttk.Combobox(
            toolbar,
            values=['All', 'Paid', 'Unpaid', 'Overdue'],
            width=12,
            state='readonly'
        )
        status_filter.set('All')
        status_filter.pack(side='left', padx=5)
        
        filter_btn = tk.Button(toolbar, text='Apply Filter')
        self.theme.style_button(filter_btn, 'secondary')
        filter_btn.pack(side='left', padx=5)
        
        # New Invoice button
        new_btn = tk.Button(toolbar, text='+ New Invoice', command=self.create_invoice_dialog)
        self.theme.style_button(new_btn, 'success')
        new_btn.pack(side='right', padx=5)
        
        # Print button
        print_btn = tk.Button(toolbar, text='🖨️ Print', command=self.print_invoice_dialog)
        self.theme.style_button(print_btn, 'primary')
        print_btn.pack(side='right', padx=5)
        
        # Invoices table
        table_frame = ModernCard(inv_frame, title="Invoice Management")
        table_frame.pack(fill='both', expand=True, pady=10)
        
        # Create treeview
        columns = ('Invoice #', 'RO #', 'Customer', 'Date', 'Due Date', 'Total', 'Status', 'Actions')
        tree = ModernTreeview(table_frame.content, columns=columns, show='headings', height=20)
        
        # Configure columns
        tree.heading('Invoice #', text='Invoice #')
        tree.heading('RO #', text='RO #')
        tree.heading('Customer', text='Customer')
        tree.heading('Date', text='Date')
        tree.heading('Due Date', text='Due Date')
        tree.heading('Total', text='Total')
        tree.heading('Status', text='Status')
        tree.heading('Actions', text='Actions')
        
        tree.column('Invoice #', width=130)
        tree.column('RO #', width=100)
        tree.column('Customer', width=150)
        tree.column('Date', width=100)
        tree.column('Due Date', width=100)
        tree.column('Total', width=100)
        tree.column('Status', width=80)
        tree.column('Actions', width=80)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame.content, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load invoices
        self.load_invoices(tree)
        
        # Add buttons in the Actions column via tags
        tree.bind('<Double-Button-1>', self.on_invoice_double_click)
        
        # Context menu
        self.create_invoice_context_menu(tree)
    
    def create_invoice_context_menu(self, tree):
        """Create right-click context menu for invoices"""
        menu = tk.Menu(tree, tearoff=0, bg=self.theme.colors['bg_secondary'],
                      fg=self.theme.colors['text_primary'])
        menu.add_command(label="Print Invoice", command=lambda: self.print_selected_invoice(tree))
        menu.add_command(label="Mark as Paid", command=lambda: self.mark_invoice_paid(tree))
        menu.add_command(label="Email Invoice", command=lambda: self.email_invoice(tree))
        menu.add_separator()
        menu.add_command(label="View Details", command=lambda: self.view_invoice_details(tree))
        
        def show_menu(event):
            item = tree.identify_row(event.y)
            if item:
                tree.selection_set(item)
                menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', show_menu)
    
    def load_invoices(self, tree):
        """Load invoices into treeview"""
        for item in tree.get_children():
            tree.delete(item)
        
        invoices = self.db.get_invoices()
        
        for inv in invoices:
            created = inv[3][:10] if inv[3] else ''
            due = inv[4][:10] if inv[4] else ''
            total = f"₱{inv[7]:,.2f}" if inv[7] else '₱0.00'
            status = "Paid" if inv[8] == 1 else "Unpaid"
            
            # Check if overdue
            if not inv[8] and inv[4] and inv[4] < datetime.datetime.now().isoformat():
                status = "Overdue"
            
            # Add action buttons as text
            actions = "🖨️ 👁️"
            
            tree.insert('', 'end', values=(
                inv[1], inv[10], inv[11], created, due, total, status, actions
            ), tags=(status.lower(),))
        
        # Configure tags for coloring
        tree.tag_configure('paid', foreground=self.theme.colors['success'])
        tree.tag_configure('unpaid', foreground=self.theme.colors['warning'])
        tree.tag_configure('overdue', foreground=self.theme.colors['accent'])
    
    def on_invoice_double_click(self, event):
        """Handle double-click on invoice"""
        tree = event.widget
        item = tree.selection()[0] if tree.selection() else None
        if item:
            self.view_invoice_details(tree)
    
    # ==================== INVOICE FUNCTIONS ====================
    
    def create_invoice_dialog(self):
        """Dialog to create a new invoice"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Create New Invoice")
        dialog.geometry("500x400")
        dialog.configure(bg=self.theme.colors['card_bg'])
        
        # Make dialog modal
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        # Content
        content = tk.Frame(dialog, bg=self.theme.colors['card_bg'], padx=30, pady=20)
        content.pack(fill='both', expand=True)
        
        tk.Label(
            content,
            text="Create New Invoice",
            font=self.theme.FONTS['subheading'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary']
        ).pack(pady=(0, 20))
        
        # Get completed repair orders without invoices
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ro.id, ro.ro_number, c.first_name || ' ' || c.last_name as customer_name,
                   ro.total
            FROM repair_orders ro
            JOIN customers c ON ro.customer_id = c.id
            WHERE ro.status IN ('✅ Completed', '🔧 In Progress')
            AND ro.id NOT IN (SELECT ro_id FROM invoices)
        ''')
        available_ros = cursor.fetchall()
        conn.close()
        
        if not available_ros:
            tk.Label(
                content,
                text="No completed repair orders available for invoicing.",
                font=self.theme.FONTS['body'],
                bg=self.theme.colors['card_bg'],
                fg=self.theme.colors['text_secondary']
            ).pack(pady=20)
            
            close_btn = tk.Button(content, text='Close', command=dialog.destroy)
            self.theme.style_button(close_btn, 'primary')
            close_btn.pack(pady=20)
            return
        
        # RO Selection
        tk.Label(
            content,
            text="Select Repair Order:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        ro_var = tk.StringVar()
        ro_combo = ttk.Combobox(
            content,
            textvariable=ro_var,
            values=[f"{ro[1]} - {ro[2]} (₱{ro[3]:.2f})" for ro in available_ros],
            state='readonly',
            width=50
        )
        ro_combo.pack(fill='x', pady=5)
        
        # Due Date
        tk.Label(
            content,
            text="Due Date (days from now):",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        due_days = tk.StringVar(value="15")
        due_entry = ModernEntry(content, placeholder="Enter days")
        due_entry.set("15")
        due_entry.pack(fill='x', pady=5)
        
        # Notes
        tk.Label(
            content,
            text="Invoice Notes:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        notes_text = tk.Text(
            content,
            font=self.theme.FONTS['body'],
            height=4,
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border']
        )
        notes_text.pack(fill='x')
        
        # Buttons
        button_frame = tk.Frame(content, bg=self.theme.colors['card_bg'])
        button_frame.pack(fill='x', pady=20)
        
        def generate_invoice():
            if not ro_var.get():
                messagebox.showerror("Error", "Please select a repair order")
                return
            
            # Get selected RO ID
            selected_index = ro_combo.current()
            ro_id = available_ros[selected_index][0]
            
            # Get due date
            try:
                days = int(due_entry.get())
                due_date = (datetime.datetime.now() + datetime.timedelta(days=days)).isoformat()
            except:
                due_date = (datetime.datetime.now() + datetime.timedelta(days=15)).isoformat()
            
            # Get RO details
            ro_details = self.db.get_ro_details(ro_id)
            if not ro_details:
                messagebox.showerror("Error", "Could not retrieve repair order details")
                return
            
            # Prepare invoice data
            ro_info = ro_details['ro_info']
            
            # Calculate totals
            subtotal = ro_info[12] if ro_info[12] else 0
            tax = ro_info[13] if ro_info[13] else 0
            total = ro_info[14] if ro_info[14] else 0
            
            invoice_data = {
                'due_date': due_date,
                'subtotal': subtotal,
                'tax': tax,
                'total': total,
                'notes': notes_text.get('1.0', 'end-1c')
            }
            
            # Create invoice in database
            try:
                invoice_id, invoice_number = self.db.create_invoice(ro_id, invoice_data)
                
                # Prepare customer data for PDF
                customer_data = {
                    'first_name': ro_info[15],
                    'last_name': ro_info[16],
                    'address': ro_info[19],
                    'city': ro_info[20],
                    'state': ro_info[21],
                    'zip_code': ro_info[22],
                    'phone': ro_info[17],
                    'email': ro_info[18]
                }
                
                vehicle_data = {
                    'year': ro_info[23],
                    'make': ro_info[24],
                    'model': ro_info[25],
                    'vin': ro_info[26],
                    'license_plate': ro_info[27],
                    'mileage': ro_info[28]
                }
                
                # Prepare items data
                items_data = []
                for part in ro_details['parts']:
                    items_data.append({
                        'description': part[0],
                        'quantity': part[1],
                        'unit_price': part[2],
                        'total': part[3]
                    })
                
                labor_data = []
                for labor in ro_details['labor']:
                    labor_data.append({
                        'description': labor[0],
                        'hours': labor[1],
                        'rate': labor[2],
                        'total': labor[3]
                    })
                
                ro_data = {
                    'ro_number': ro_info[1]
                }
                
                # Generate PDF invoice
                pdf_path = self.invoice_gen.generate_invoice(
                    ro_data, customer_data, vehicle_data, items_data, labor_data
                )
                
                messagebox.showinfo("Success", 
                                   f"Invoice {invoice_number} created successfully!\n\n"
                                   f"PDF saved to: {pdf_path}")
                
                dialog.destroy()
                
                # Refresh invoices tab
                self.refresh_invoices_tab()
                
                # Open the PDF
                webbrowser.open(pdf_path)
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create invoice: {str(e)}")
        
        generate_btn = tk.Button(button_frame, text='Generate Invoice', command=generate_invoice)
        self.theme.style_button(generate_btn, 'success')
        generate_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(button_frame, text='Cancel', command=dialog.destroy)
        self.theme.style_button(cancel_btn, 'secondary')
        cancel_btn.pack(side='left', padx=5)
    
    def print_invoice_dialog(self):
        """Dialog to select and print an invoice"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Print Invoice")
        dialog.geometry("600x500")
        dialog.configure(bg=self.theme.colors['card_bg'])
        
        # Make dialog modal
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (500 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        # Content
        content = tk.Frame(dialog, bg=self.theme.colors['card_bg'], padx=20, pady=20)
        content.pack(fill='both', expand=True)
        
        tk.Label(
            content,
            text="Select Invoice to Print",
            font=self.theme.FONTS['subheading'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary']
        ).pack(pady=(0, 20))
        
        # Get all invoices
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT i.id, i.invoice_number, ro.ro_number, 
                   c.first_name || ' ' || c.last_name as customer_name,
                   i.total, i.paid
            FROM invoices i
            JOIN repair_orders ro ON i.ro_id = ro.id
            JOIN customers c ON ro.customer_id = c.id
            ORDER BY i.created_date DESC
        ''')
        invoices = cursor.fetchall()
        conn.close()
        
        # Create treeview for invoice selection
        columns = ('ID', 'Invoice #', 'RO #', 'Customer', 'Total', 'Paid')
        tree = ModernTreeview(content, columns=columns, show='headings', height=12)
        
        tree.heading('ID', text='ID')
        tree.heading('Invoice #', text='Invoice #')
        tree.heading('RO #', text='RO #')
        tree.heading('Customer', text='Customer')
        tree.heading('Total', text='Total')
        tree.heading('Paid', text='Paid')
        
        tree.column('ID', width=50)
        tree.column('Invoice #', width=120)
        tree.column('RO #', width=100)
        tree.column('Customer', width=150)
        tree.column('Total', width=100)
        tree.column('Paid', width=60)
        
        scrollbar = ttk.Scrollbar(content, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load invoices
        for inv in invoices:
            paid = "Yes" if inv[5] == 1 else "No"
            tree.insert('', 'end', values=(
                inv[0], inv[1], inv[2], inv[3], f"₱{inv[4]:,.2f}", paid
            ))
        
        # Buttons
        button_frame = tk.Frame(content, bg=self.theme.colors['card_bg'])
        button_frame.pack(fill='x', pady=20)
        
        def print_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showerror("Error", "Please select an invoice")
                return
            
            item = tree.item(selected[0])
            invoice_id = item['values'][0]
            
            # In a real app, you would retrieve the PDF path from database
            # and print it. For demo, we'll show a message.
            messagebox.showinfo("Print", f"Printing invoice #{item['values'][1]}\n\n"
                                        "In a production environment, this would send the PDF to the printer.")
            dialog.destroy()
        
        print_btn = tk.Button(button_frame, text='Print Selected', command=print_selected)
        self.theme.style_button(print_btn, 'primary')
        print_btn.pack(side='left', padx=5)
        
        preview_btn = tk.Button(button_frame, text='Preview', 
                               command=lambda: self.preview_invoice(tree))
        self.theme.style_button(preview_btn, 'secondary')
        preview_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(button_frame, text='Close', command=dialog.destroy)
        self.theme.style_button(cancel_btn, 'secondary')
        cancel_btn.pack(side='left', padx=5)
    
    def preview_invoice(self, tree):
        """Preview selected invoice"""
        selected = tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select an invoice")
            return
        
        item = tree.item(selected[0])
        messagebox.showinfo("Preview", f"Previewing invoice #{item['values'][1]}\n\n"
                                      "This would show a PDF preview in a real application.")
    
    def create_invoice_from_ro(self, tree):
        """Create invoice from selected repair order"""
        selected = tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a repair order")
            return
        
        # This would open the create invoice dialog with the RO pre-selected
        self.create_invoice_dialog()
    
    def print_invoice_from_ro(self, tree):
        """Print invoice for selected repair order"""
        selected = tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a repair order")
            return
        
        messagebox.showinfo("Print", "This would print the invoice for the selected repair order.")
    
    def mark_ro_completed(self, tree):
        """Mark repair order as completed"""
        selected = tree.selection()
        if not selected:
            return
        
        # In a real app, update database
        messagebox.showinfo("Success", "Repair order marked as completed")
    
    def view_ro_details(self, tree):
        """View repair order details"""
        selected = tree.selection()
        if not selected:
            return
        
        messagebox.showinfo("Details", "This would show detailed repair order information.")
    
    def print_selected_invoice(self, tree):
        """Print the selected invoice from context menu"""
        selected = tree.selection()
        if not selected:
            return
        
        item = tree.item(selected[0])
        messagebox.showinfo("Print", f"Printing invoice #{item['values'][0]}")
    
    def mark_invoice_paid(self, tree):
        """Mark selected invoice as paid"""
        selected = tree.selection()
        if not selected:
            return
        
        result = messagebox.askyesno("Confirm", "Mark this invoice as paid?")
        if result:
            # In a real app, update database
            messagebox.showinfo("Success", "Invoice marked as paid")
            self.refresh_invoices_tab()
    
    def email_invoice(self, tree):
        """Email the selected invoice"""
        selected = tree.selection()
        if not selected:
            return
        
        messagebox.showinfo("Email", "This would email the invoice to the customer.")
    
    def view_invoice_details(self, tree):
        """View invoice details"""
        selected = tree.selection()
        if not selected:
            return
        
        item = tree.item(selected[0])
        messagebox.showinfo("Invoice Details", 
                           f"Invoice #{item['values'][0]}\n"
                           f"RO #{item['values'][1]}\n"
                           f"Customer: {item['values'][2]}\n"
                           f"Date: {item['values'][3]}\n"
                           f"Due Date: {item['values'][4]}\n"
                           f"Total: {item['values'][5]}\n"
                           f"Status: {item['values'][6]}")
    
    def create_invoice_for_customer(self, tree):
        """Create invoice for selected customer"""
        selected = tree.selection()
        if not selected:
            return
        
        self.create_invoice_dialog()
    
    def view_customer_history(self, tree):
        """View customer history"""
        selected = tree.selection()
        if not selected:
            return
        
        messagebox.showinfo("Customer History", "This would show customer service history.")
    
    def refresh_invoices_tab(self):
        """Refresh the invoices tab data"""
        for tab in self.notebook.tabs():
            if self.notebook.tab(tab, "text") == "💰 Invoices":
                invoices_tab = self.notebook.nametowidget(tab)
                for child in invoices_tab.winfo_children():
                    if isinstance(child, tk.Frame):
                        for frame in child.winfo_children():
                            if isinstance(frame, ModernCard):
                                for content in frame.winfo_children():
                                    if isinstance(content, ttk.Treeview):
                                        self.load_invoices(content)
                                        return
    
    def show_invoices_tab(self):
        """Switch to invoices tab"""
        for i, tab in enumerate(self.notebook.tabs()):
            if self.notebook.tab(tab, "text") == "💰 Invoices":
                self.notebook.select(i)
                break
    
    def invoice_settings(self):
        """Show invoice settings dialog - Dark Mode"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Invoice Settings")
        dialog.geometry("600x500")
        dialog.configure(bg=self.theme.colors['card_bg'])
        
        # Make dialog modal
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (500 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        # Create scrollable frame for content
        canvas = tk.Canvas(dialog, bg=self.theme.colors['card_bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.theme.colors['card_bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=20)
        scrollbar.pack(side="right", fill="y", pady=20)
        
        # Title
        tk.Label(
            scrollable_frame,
            text="Invoice Settings",
            font=self.theme.FONTS['subheading'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary']
        ).pack(pady=(0, 20))
        
        # Company Information Section
        company_frame = tk.LabelFrame(
            scrollable_frame,
            text="Company Information",
            font=self.theme.FONTS['title'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary'],
            bd=1,
            relief='solid',
            padx=10,
            pady=10
        )
        company_frame.pack(fill='x', pady=10)
        
        # Company settings
        company_settings = [
            ("Company Name:", "company_name", self.invoice_gen.company_name),
            ("Address:", "address", self.invoice_gen.company_address),
            ("City/State/Zip:", "city", self.invoice_gen.company_city),
            ("Phone:", "phone", self.invoice_gen.company_phone),
            ("Email:", "email", self.invoice_gen.company_email),
        ]
        
        company_entries = {}
        for i, (label, key, value) in enumerate(company_settings):
            frame = tk.Frame(company_frame, bg=self.theme.colors['card_bg'])
            frame.pack(fill='x', pady=5)
            
            tk.Label(
                frame,
                text=label,
                font=self.theme.FONTS['body'],
                bg=self.theme.colors['card_bg'],
                fg=self.theme.colors['text_secondary'],
                width=15,
                anchor='w'
            ).pack(side='left')
            
            entry = tk.Entry(
                frame,
                font=self.theme.FONTS['body'],
                bg=self.theme.colors['bg_tertiary'],
                fg=self.theme.colors['text_primary'],
                relief='solid',
                bd=1,
                highlightbackground=self.theme.colors['border']
            )
            entry.insert(0, value)
            entry.pack(side='left', fill='x', expand=True, padx=(5, 0))
            company_entries[key] = entry
        
        # Tax and Invoice Settings Section
        settings_frame = tk.LabelFrame(
            scrollable_frame,
            text="Invoice Settings",
            font=self.theme.FONTS['title'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary'],
            bd=1,
            relief='solid',
            padx=10,
            pady=10
        )
        settings_frame.pack(fill='x', pady=10)
        
        # Tax Rate
        tax_frame = tk.Frame(settings_frame, bg=self.theme.colors['card_bg'])
        tax_frame.pack(fill='x', pady=5)
        
        tk.Label(
            tax_frame,
            text="Tax Rate (%):",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            width=15,
            anchor='w'
        ).pack(side='left')
        
        tax_entry = tk.Entry(
            tax_frame,
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border'],
            width=10
        )
        tax_entry.insert(0, str(self.invoice_gen.tax_rate * 100))
        tax_entry.pack(side='left', padx=(5, 0))
        
        # Default Due Days
        due_frame = tk.Frame(settings_frame, bg=self.theme.colors['card_bg'])
        due_frame.pack(fill='x', pady=5)
        
        tk.Label(
            due_frame,
            text="Default Due (days):",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            width=15,
            anchor='w'
        ).pack(side='left')
        
        due_entry = tk.Entry(
            due_frame,
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border'],
            width=10
        )
        due_entry.insert(0, "15")
        due_entry.pack(side='left', padx=(5, 0))
        
        # Invoice Number Prefix
        prefix_frame = tk.Frame(settings_frame, bg=self.theme.colors['card_bg'])
        prefix_frame.pack(fill='x', pady=5)
        
        tk.Label(
            prefix_frame,
            text="Invoice Prefix:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            width=15,
            anchor='w'
        ).pack(side='left')
        
        prefix_entry = tk.Entry(
            prefix_frame,
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border'],
            width=10
        )
        prefix_entry.insert(0, "INV-")
        prefix_entry.pack(side='left', padx=(5, 0))
        
        # Invoice Footer Text
        footer_frame = tk.Frame(settings_frame, bg=self.theme.colors['card_bg'])
        footer_frame.pack(fill='x', pady=5)
        
        tk.Label(
            footer_frame,
            text="Footer Text:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(anchor='w', pady=(10, 5))
        
        footer_text = tk.Text(
            footer_frame,
            font=self.theme.FONTS['body'],
            height=3,
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border']
        )
        footer_text.insert('1.0', "Thank you for your business! Payment is due within 15 days.")
        footer_text.pack(fill='x')
        
        # Logo Path (optional)
        logo_frame = tk.Frame(settings_frame, bg=self.theme.colors['card_bg'])
        logo_frame.pack(fill='x', pady=5)
        
        tk.Label(
            logo_frame,
            text="Logo Path:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            width=15,
            anchor='w'
        ).pack(side='left')
        
        logo_entry = tk.Entry(
            logo_frame,
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border']
        )
        logo_entry.pack(side='left', fill='x', expand=True, padx=(5, 0))
        
        def browse_logo():
            filename = filedialog.askopenfilename(
                title="Select Logo Image",
                filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp")]
            )
            if filename:
                logo_entry.delete(0, tk.END)
                logo_entry.insert(0, filename)
        
        browse_btn = tk.Button(logo_frame, text="Browse", command=browse_logo,
                              font=self.theme.FONTS['small'],
                              bg=self.theme.colors['secondary'],
                              fg='white', bd=0, padx=10, pady=2)
        browse_btn.pack(side='left', padx=(5, 0))
        
        # Buttons
        button_frame = tk.Frame(scrollable_frame, bg=self.theme.colors['card_bg'])
        button_frame.pack(fill='x', pady=20)
        
        def save_settings():
            try:
                # Save company information
                self.invoice_gen.company_name = company_entries['company_name'].get()
                self.invoice_gen.company_address = company_entries['address'].get()
                self.invoice_gen.company_city = company_entries['city'].get()
                self.invoice_gen.company_phone = company_entries['phone'].get()
                self.invoice_gen.company_email = company_entries['email'].get()
                
                # Save tax rate
                tax_rate = float(tax_entry.get()) / 100
                if 0 <= tax_rate <= 1:
                    self.invoice_gen.tax_rate = tax_rate
                else:
                    raise ValueError("Tax rate must be between 0 and 100")
                
                messagebox.showinfo("Success", "Invoice settings saved successfully!")
                dialog.destroy()
                
            except ValueError as e:
                messagebox.showerror("Error", f"Invalid input: {str(e)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save settings: {str(e)}")
        
        save_btn = tk.Button(button_frame, text='Save Settings', command=save_settings)
        self.theme.style_button(save_btn, 'success')
        save_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(button_frame, text='Cancel', command=dialog.destroy)
        self.theme.style_button(cancel_btn, 'secondary')
        cancel_btn.pack(side='left', padx=5)
        
        # Reset to defaults button
        def reset_defaults():
            company_entries['company_name'].delete(0, tk.END)
            company_entries['company_name'].insert(0, "ProAuto Repair Shop")
            
            company_entries['address'].delete(0, tk.END)
            company_entries['address'].insert(0, "123 Auto Lane")
            
            company_entries['city'].delete(0, tk.END)
            company_entries['city'].insert(0, "Motor City, MC 12345")
            
            company_entries['phone'].delete(0, tk.END)
            company_entries['phone'].insert(0, "(555) 555-0123")
            
            company_entries['email'].delete(0, tk.END)
            company_entries['email'].insert(0, "billing@proauto.com")
            
            tax_entry.delete(0, tk.END)
            tax_entry.insert(0, "8.0")
            
            due_entry.delete(0, tk.END)
            due_entry.insert(0, "15")
            
            prefix_entry.delete(0, tk.END)
            prefix_entry.insert(0, "INV-")
            
            footer_text.delete('1.0', tk.END)
            footer_text.insert('1.0', "Thank you for your business! Payment is due within 15 days.")
            
            logo_entry.delete(0, tk.END)
        
        reset_btn = tk.Button(button_frame, text='Reset to Defaults', command=reset_defaults)
        self.theme.style_button(reset_btn, 'warning')
        reset_btn.pack(side='left', padx=5)
    
    # ==================== INVENTORY TAB ====================
    
    def create_inventory_tab(self):
        """Create inventory management tab - Dark Mode"""
        inv_frame = ttk.Frame(self.notebook)
        self.notebook.add(inv_frame, text="📦 Inventory")
        
        # Toolbar
        toolbar = tk.Frame(inv_frame, bg=self.theme.colors['bg_primary'])
        toolbar.pack(fill='x', pady=10)
        
        # Search
        search_frame = tk.Frame(toolbar, bg=self.theme.colors['bg_primary'])
        search_frame.pack(side='left')
        
        search_entry = ModernEntry(search_frame, placeholder='Search parts...', width=30)
        search_entry.pack(side='left', padx=5)
        
        search_btn = tk.Button(search_frame, text='🔍 Search')
        self.theme.style_button(search_btn, 'primary')
        search_btn.pack(side='left')
        
        # Add part button
        add_btn = tk.Button(toolbar, text='+ Add Part', command=self.add_part)
        self.theme.style_button(add_btn, 'success')
        add_btn.pack(side='right')
        
        # Low stock warning
        low_stock_btn = tk.Button(toolbar, text='⚠️ Low Stock Alert', command=self.show_low_stock)
        self.theme.style_button(low_stock_btn, 'warning')
        low_stock_btn.pack(side='right', padx=5)
        
        # Inventory table
        table_frame = ModernCard(inv_frame, title="Parts Inventory")
        table_frame.pack(fill='both', expand=True, pady=10)
        
        # Create treeview
        columns = ('Part #', 'Description', 'Qty', 'Location', 'Cost', 'Retail', 'Source', 'Min Stock')
        tree = ModernTreeview(table_frame.content, columns=columns, show='headings', height=20)
        
        # Configure columns
        tree.heading('Part #', text='Part #')
        tree.heading('Description', text='Description')
        tree.heading('Qty', text='Qty')
        tree.heading('Location', text='Location')
        tree.heading('Cost', text='Cost')
        tree.heading('Retail', text='Retail')
        tree.heading('Source', text='Source')
        tree.heading('Min Stock', text='Min Stock')
        
        tree.column('Part #', width=100)
        tree.column('Description', width=200)
        tree.column('Qty', width=70)
        tree.column('Location', width=80)
        tree.column('Cost', width=80)
        tree.column('Retail', width=80)
        tree.column('Source', width=100)
        tree.column('Min Stock', width=70)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame.content, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Load parts
        self.load_parts(tree)
    
    def load_parts(self, tree):
        """Load parts into treeview - Dark Mode"""
        for item in tree.get_children():
            tree.delete(item)
        
        parts = self.db.get_parts()
        
        for part in parts:
            cost = f"₱{part[4]:,.2f}"
            retail = f"₱{part[5]:,.2f}"
            
            qty = part[3]
            min_stock = part[8]
            tags = []
            if qty <= min_stock:
                tags = ['low_stock']
            
            tree.insert('', 'end', values=(
                part[1], part[2], qty, part[7] or '', cost, retail, part[6], min_stock
            ), tags=tags)
        
        # Configure tag for low stock
        tree.tag_configure('low_stock', foreground=self.theme.colors['accent'])
    
    # ==================== REPORTS TAB ====================
    
    def create_reports_tab(self):
        """Create reports tab - Dark Mode"""
        reports_frame = ttk.Frame(self.notebook)
        self.notebook.add(reports_frame, text="📈 Reports")
        
        # Report cards
        cards_frame = tk.Frame(reports_frame, bg=self.theme.colors['bg_primary'])
        cards_frame.pack(fill='both', expand=True, pady=20)
        
        reports = [
            ("Sales Report", "💰", "View daily, weekly, and monthly sales"),
            ("Inventory Report", "📦", "Stock levels and reorder suggestions"),
            ("Service History", "🔧", "Customer service records"),
            ("Invoice Report", "🧾", "Invoice status and payment tracking"),
            ("Customer Analysis", "👥", "Customer loyalty and spending patterns"),
            ("Financial Summary", "💵", "Profit and loss statements"),
        ]
        
        for i, (title, icon, desc) in enumerate(reports):
            card = self.create_report_card(cards_frame, title, icon, desc)
            row = i // 3
            col = i % 3
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            cards_frame.grid_columnconfigure(col, weight=1)
            cards_frame.grid_rowconfigure(row, weight=1)
    
    def create_report_card(self, parent, title, icon, description):
        """Create a professional report card - Dark Mode"""
        card = tk.Frame(
            parent,
            bg=self.theme.colors['card_bg'],
            highlightbackground=self.theme.colors['border'],
            highlightthickness=1,
            bd=0,
            width=300,
            height=200
        )
        card.pack_propagate(False)
        
        content = tk.Frame(card, bg=self.theme.colors['card_bg'])
        content.pack(expand=True, fill='both', padx=20, pady=20)
        
        icon_label = tk.Label(
            content,
            text=icon,
            font=('Segoe UI', 32),
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['secondary']
        )
        icon_label.pack(pady=(0, 10))
        
        title_label = tk.Label(
            content,
            text=title,
            font=self.theme.FONTS['title'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary']
        )
        title_label.pack()
        
        desc_label = tk.Label(
            content,
            text=description,
            font=self.theme.FONTS['small'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            wraplength=250
        )
        desc_label.pack(pady=10)
        
        view_btn = tk.Button(content, text='View Report →', 
                            command=lambda: self.show_report(title))
        self.theme.style_button(view_btn, 'primary')
        view_btn.pack()
        
        return card
    
    def show_report(self, report_title):
        """Show selected report"""
        messagebox.showinfo("Report", f"Viewing {report_title}\n\nThis feature is coming soon!")
    
    # ==================== REPORT FUNCTIONS ====================
    
    def show_sales_report(self):
        """Show sales report"""
        self.show_report("Sales Report")
    
    def show_inventory_report(self):
        """Show inventory report"""
        self.show_report("Inventory Report")
    
    def show_customer_report(self):
        """Show customer report"""
        self.show_report("Customer Report")
    
    def show_invoice_report(self):
        """Show invoice report"""
        self.show_report("Invoice Report")
    
    # ==================== DIALOGS ====================
    
    def new_customer(self):
        """New customer dialog - Dark Mode"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Customer")
        dialog.geometry("600x700")
        dialog.configure(bg=self.theme.colors['card_bg'])
        
        # Make dialog modal
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (700 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        # Form
        form_frame = tk.Frame(dialog, bg=self.theme.colors['card_bg'], padx=40, pady=30)
        form_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(
            form_frame,
            text="Add New Customer",
            font=self.theme.FONTS['subheading'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary']
        )
        title_label.pack(pady=(0, 20))
        
        # Form fields
        fields = [
            ('First Name *', 'first_name'),
            ('Last Name *', 'last_name'),
            ('Phone *', 'phone'),
            ('Email', 'email'),
            ('Address', 'address'),
            ('City', 'city'),
            ('State', 'state'),
            ('ZIP Code', 'zip'),
        ]
        
        entries = {}
        for label, key in fields:
            entry = ModernEntry(form_frame, label=label)
            entry.pack(fill='x', pady=5)
            entries[key] = entry
        
        # Notes
        notes_label = tk.Label(
            form_frame,
            text="Notes",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        )
        notes_label.pack(fill='x', pady=(10, 5))
        
        notes_text = tk.Text(
            form_frame,
            font=self.theme.FONTS['body'],
            height=4,
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border']
        )
        notes_text.pack(fill='x')
        
        # Buttons
        button_frame = tk.Frame(form_frame, bg=self.theme.colors['card_bg'])
        button_frame.pack(fill='x', pady=20)
        
        def save_customer():
            # Validate required fields
            required = ['first_name', 'last_name', 'phone']
            for field in required:
                if not entries[field].get():
                    messagebox.showerror("Error", f"{field.replace('_', ' ').title()} is required")
                    return
            
            # Prepare data
            data = {
                'first_name': entries['first_name'].get(),
                'last_name': entries['last_name'].get(),
                'phone': entries['phone'].get(),
                'email': entries['email'].get(),
                'address': entries['address'].get(),
                'city': entries['city'].get(),
                'state': entries['state'].get(),
                'zip_code': entries['zip'].get(),
                'notes': notes_text.get('1.0', 'end-1c')
            }
            
            # Save to database
            try:
                customer_id = self.db.add_customer(data)
                messagebox.showinfo("Success", f"Customer added successfully!\nID: {customer_id}")
                dialog.destroy()
                # Refresh customers tab
                self.refresh_customers_tab()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add customer: {str(e)}")
        
        def refresh_customers_tab():
            """Refresh the customers tab data"""
            for tab in self.notebook.tabs():
                if self.notebook.tab(tab, "text") == "👥 Customers":
                    customers_tab = self.notebook.nametowidget(tab)
                    for child in customers_tab.winfo_children():
                        if isinstance(child, tk.Frame):
                            for frame in child.winfo_children():
                                if isinstance(frame, ModernCard):
                                    for content in frame.winfo_children():
                                        if isinstance(content, ttk.Treeview):
                                            self.load_customers(content)
                                            return
        
        save_btn = tk.Button(button_frame, text='Save Customer', command=save_customer)
        self.theme.style_button(save_btn, 'success')
        save_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(button_frame, text='Cancel', command=dialog.destroy)
        self.theme.style_button(cancel_btn, 'secondary')
        cancel_btn.pack(side='left', padx=5)
    
    def new_repair_order(self):
        """New repair order dialog - Dark Mode"""
        dialog = tk.Toplevel(self.root)
        dialog.title("New Repair Order")
        dialog.geometry("700x600")
        dialog.configure(bg=self.theme.colors['card_bg'])
        
        # Make dialog modal
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (700 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        # Content
        content = tk.Frame(dialog, bg=self.theme.colors['card_bg'], padx=30, pady=20)
        content.pack(fill='both', expand=True)
        
        tk.Label(
            content,
            text="New Repair Order",
            font=self.theme.FONTS['subheading'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary']
        ).pack(pady=(0, 20))
        
        # Customer Selection
        tk.Label(
            content,
            text="Select Customer:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        # Get customers for dropdown
        customers = self.db.get_customers()
        customer_list = [f"{c[0]} - {c[1]} {c[2]} ({c[3]})" for c in customers]
        
        customer_combo = ttk.Combobox(
            content,
            values=customer_list,
            state='readonly',
            width=60
        )
        customer_combo.pack(fill='x', pady=5)
        
        # Vehicle Selection (simplified)
        tk.Label(
            content,
            text="Vehicle (if known):",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        vehicle_entry = ModernEntry(content, placeholder="Enter vehicle info or select from customer")
        vehicle_entry.pack(fill='x', pady=5)
        
        # Complaint
        tk.Label(
            content,
            text="Customer Complaint:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        complaint_text = tk.Text(
            content,
            font=self.theme.FONTS['body'],
            height=4,
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border']
        )
        complaint_text.pack(fill='x')
        
        # Notes
        tk.Label(
            content,
            text="Additional Notes:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        notes_text = tk.Text(
            content,
            font=self.theme.FONTS['body'],
            height=4,
            bg=self.theme.colors['bg_tertiary'],
            fg=self.theme.colors['text_primary'],
            relief='solid',
            bd=1,
            highlightbackground=self.theme.colors['border']
        )
        notes_text.pack(fill='x')
        
        # Buttons
        button_frame = tk.Frame(content, bg=self.theme.colors['card_bg'])
        button_frame.pack(fill='x', pady=20)
        
        def save_ro():
            if not customer_combo.get():
                messagebox.showerror("Error", "Please select a customer")
                return
            
            messagebox.showinfo("Success", "Repair order created successfully!\n\nThis is a demo - in production, this would save to database.")
            dialog.destroy()
        
        save_btn = tk.Button(button_frame, text='Create Repair Order', command=save_ro)
        self.theme.style_button(save_btn, 'success')
        save_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(button_frame, text='Cancel', command=dialog.destroy)
        self.theme.style_button(cancel_btn, 'secondary')
        cancel_btn.pack(side='left', padx=5)
    
    def add_part(self):
        """Add part dialog - Dark Mode"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Part")
        dialog.geometry("600x650")
        dialog.configure(bg=self.theme.colors['card_bg'])
        
        # Make dialog modal
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (650 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        # Content
        content = tk.Frame(dialog, bg=self.theme.colors['card_bg'], padx=30, pady=20)
        content.pack(fill='both', expand=True)
        
        tk.Label(
            content,
            text="Add New Part",
            font=self.theme.FONTS['subheading'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_primary']
        ).pack(pady=(0, 20))
        
        # Form fields
        fields = [
            ('Part Number *', 'part_number'),
            ('Description *', 'description'),
            ('Quantity', 'quantity'),
            ('Cost', 'cost'),
            ('Retail Price', 'retail'),
            ('Location', 'location'),
            ('Minimum Stock', 'min_stock'),
        ]
        
        entries = {}
        for label, key in fields:
            entry = ModernEntry(content, label=label)
            entry.pack(fill='x', pady=5)
            entries[key] = entry
        
        # Source dropdown
        tk.Label(
            content,
            text="Source:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        source_combo = ttk.Combobox(
            content,
            values=[s.value for s in PartSource],
            state='readonly'
        )
        source_combo.set(PartSource.NAPA.value)
        source_combo.pack(fill='x', pady=5)
        
        # Category
        tk.Label(
            content,
            text="Category:",
            font=self.theme.FONTS['body'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['text_secondary'],
            anchor='w'
        ).pack(fill='x', pady=(10, 5))
        
        category_combo = ttk.Combobox(
            content,
            values=['Filters', 'Brakes', 'Engine', 'Transmission', 'Electrical', 'Suspension', 'Other'],
            state='readonly'
        )
        category_combo.set('Other')
        category_combo.pack(fill='x', pady=5)
        
        # Buttons
        button_frame = tk.Frame(content, bg=self.theme.colors['card_bg'])
        button_frame.pack(fill='x', pady=20)
        
        def save_part():
            messagebox.showinfo("Success", "Part added successfully!\n\nThis is a demo - in production, this would save to database.")
            dialog.destroy()
        
        save_btn = tk.Button(button_frame, text='Add Part', command=save_part)
        self.theme.style_button(save_btn, 'success')
        save_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(button_frame, text='Cancel', command=dialog.destroy)
        self.theme.style_button(cancel_btn, 'secondary')
        cancel_btn.pack(side='left', padx=5)
    
    def show_low_stock(self):
        """Show low stock items dialog - Dark Mode"""
        parts = self.db.get_parts()
        low_stock = [p for p in parts if p[3] <= p[8]]
        
        if not low_stock:
            messagebox.showinfo("Low Stock", "No low stock items found.")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Low Stock Alert")
        dialog.geometry("600x400")
        dialog.configure(bg=self.theme.colors['card_bg'])
        
        # Make dialog modal
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f'+{x}+{y}')
        
        # Title
        tk.Label(
            dialog,
            text="⚠️ Low Stock Items",
            font=self.theme.FONTS['subheading'],
            bg=self.theme.colors['card_bg'],
            fg=self.theme.colors['accent']
        ).pack(pady=20)
        
        # Treeview
        tree_frame = tk.Frame(dialog, bg=self.theme.colors['card_bg'], padx=20)
        tree_frame.pack(fill='both', expand=True)
        
        columns = ('Part #', 'Description', 'Current Qty', 'Min Stock', 'Location')
        tree = ModernTreeview(tree_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Description', width=200)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Add low stock items
        for part in low_stock:
            tree.insert('', 'end', values=(
                part[1], part[2], part[3], part[8], part[7] or ''
            ))
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.theme.colors['card_bg'])
        button_frame.pack(fill='x', pady=20)
        
        order_btn = tk.Button(button_frame, text='Create Reorder Report', 
                             command=lambda: messagebox.showinfo("Reorder", "Reorder report feature coming soon!"))
        self.theme.style_button(order_btn, 'primary')
        order_btn.pack(side='left', padx=5)
        
        close_btn = tk.Button(button_frame, text='Close', command=dialog.destroy)
        self.theme.style_button(close_btn, 'secondary')
        close_btn.pack(side='left', padx=5)
    
    def show_about(self):
        """Show about dialog - Dark Mode"""
        about_text = """
        ProAuto Shop Management System
        Professional Edition v2.0 - DARK MODE
        
        A comprehensive solution for auto repair shops.
        Features:
        • Customer & Vehicle Management
        • Repair Order Tracking
        • Parts Inventory Control
        • Professional Invoicing with PDF Generation
        • Dark Mode Interface
        • Technician Scheduling
        • Financial Reports
        
        Developed with Python & Tkinter
        © 2024 ProAuto Systems
        """
        
        messagebox.showinfo("About ProAuto", about_text)
    
    def backup_database(self):
        """Backup database"""
        try:
            backup_name = f"backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            shutil.copy2(self.db.db_path, backup_name)
            messagebox.showinfo("Success", f"Database backed up to:\n{backup_name}")
        except Exception as e:
            messagebox.showerror("Error", f"Backup failed: {str(e)}")
    
    def run(self):
        """Start the application"""
        self.root.mainloop()


# ==================== MAIN ====================

if __name__ == "__main__":
    app = AutoShopApp()
    app.run()