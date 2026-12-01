"""Library Management System - Tkinter desktop GUI.
Requires Python 3.10+, pyodbc, and Microsoft ODBC Driver 17/18 for SQL Server.
"""
import os, configparser, tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date, timedelta

try:
    import pyodbc
except ImportError:
    pyodbc = None

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(BASE, 'config.ini')

class Database:
    def __init__(self): self.conn = None
    def connect(self):
        if pyodbc is None: raise RuntimeError('pyodbc is not installed. Run: pip install pyodbc')
        c = configparser.ConfigParser(); c.read(CFG, encoding='utf-8')
        if not c.has_section('sqlserver'): raise RuntimeError('config.ini is missing. Copy config.example.ini to config.ini and fill in your SQL Server details.')
        x = c['sqlserver']; driver=x.get('driver','ODBC Driver 18 for SQL Server')
        server=x.get('server','localhost'); database=x.get('database','LibraryManagementDB')
        encrypt=x.get('encrypt','yes'); trust_cert=x.get('trust_server_certificate','no')
        if x.getboolean('trusted_connection', fallback=False):
            s=f'DRIVER={{{driver}}};SERVER={server};DATABASE={database};Trusted_Connection=yes;Encrypt={encrypt};TrustServerCertificate={trust_cert};'
        else:
            s=f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};UID={x.get('username','')};PWD={x.get('password','')};Encrypt={encrypt};TrustServerCertificate={trust_cert};"
        self.conn=pyodbc.connect(s, timeout=8)
        return self.conn
    def ensure(self):
        if self.conn is None: self.connect()
        try: self.conn.cursor().execute('SELECT 1')
        except Exception: self.connect()
    def query(self, sql, params=()):
        self.ensure(); cur=self.conn.cursor(); cur.execute(sql, params)
        if cur.description:
            cols=[d[0] for d in cur.description]; return cols, cur.fetchall()
        self.conn.commit(); return [], []
    def execute(self, sql, params=()): self.ensure(); cur=self.conn.cursor(); cur.execute(sql,params); self.conn.commit(); return cur

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('Library Management System'); self.geometry('1220x760'); self.minsize(1050,650); self.configure(bg='#f3f5fa')
        self.db=Database(); self.style=ttk.Style(self); self.style.theme_use('clam')
        self.style.configure('Treeview', rowheight=29, font=('Segoe UI',10), background='white', fieldbackground='white')
        self.style.configure('Treeview.Heading', font=('Segoe UI',10,'bold'), background='#e9edf5')
        self.style.configure('TButton', font=('Segoe UI',10), padding=7)
        self.style.configure('TEntry', padding=6)
        self.sidebar=tk.Frame(self,bg='#17243b',width=220); self.sidebar.pack(side='left',fill='y'); self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar,text='📚  LIBRARY',bg='#17243b',fg='white',font=('Segoe UI',19,'bold')).pack(pady=(28,4))
        tk.Label(self.sidebar,text='MANAGEMENT SYSTEM',bg='#17243b',fg='#9eacc3',font=('Segoe UI',8,'bold')).pack(pady=(0,28))
        self.main=tk.Frame(self,bg='#f3f5fa'); self.main.pack(side='right',fill='both',expand=True)
        self.pages=[('Dashboard','⌂',self.dashboard),('Books','▤',lambda:self.entity('Books')),('Members','♙',lambda:self.entity('Members')),('Authors','✎',lambda:self.entity('Authors')),('Categories','▦',lambda:self.entity('Categories')),('Librarians','♧',lambda:self.entity('Librarians')),('Borrow / Return','⇄',self.loans),('Reports','▥',self.reports)]
        for name,ico,fn in self.pages:
            b=tk.Button(self.sidebar,text=f'{ico}   {name}',anchor='w',command=fn,bg='#17243b',fg='#dce5f3',activebackground='#293b59',activeforeground='white',relief='flat',font=('Segoe UI',11),padx=22,pady=12,cursor='hand2'); b.pack(fill='x')
        tk.Button(self.sidebar,text='⚙  Database connection',command=self.connection_info,bg='#22324d',fg='white',relief='flat',anchor='w',padx=18,pady=12).pack(side='bottom',fill='x',pady=14,padx=10)
        self.dashboard()
    def clear(self):
        for w in self.main.winfo_children(): w.destroy()
    def header(self,title,sub='Library Management System'):
        top=tk.Frame(self.main,bg='#f3f5fa'); top.pack(fill='x',padx=30,pady=(24,16))
        tk.Label(top,text=title,bg='#f3f5fa',fg='#17243b',font=('Segoe UI',23,'bold')).pack(anchor='w')
        tk.Label(top,text=sub,bg='#f3f5fa',fg='#718096',font=('Segoe UI',10)).pack(anchor='w',pady=(4,0))
    def card(self,parent,title,value,color):
        f=tk.Frame(parent,bg='white',highlightbackground='#e4e9f1',highlightthickness=1); f.pack(side='left',fill='both',expand=True,padx=7)
        tk.Label(f,text=title,bg='white',fg='#718096',font=('Segoe UI',10,'bold')).pack(anchor='w',padx=18,pady=(17,4))
        tk.Label(f,text=str(value),bg='white',fg=color,font=('Segoe UI',25,'bold')).pack(anchor='w',padx=18,pady=(0,17))
    def db_error(self,e): messagebox.showerror('Database error',str(e))
    def dashboard(self):
        self.clear(); self.header('Dashboard','Overview of your library activity')
        row=tk.Frame(self.main,bg='#f3f5fa'); row.pack(fill='x',padx=23,pady=8)
        try:
            vals=[]
            for q in ['SELECT COUNT(*) FROM dbo.Books','SELECT COUNT(*) FROM dbo.Members','SELECT COUNT(*) FROM dbo.Loans WHERE ReturnDate IS NULL','SELECT COUNT(*) FROM dbo.vw_LoanDetails WHERE LoanStatus=N\'Overdue\'']:
                vals.append(self.db.query(q)[1][0][0])
            for title,val,col in zip(['Total books','Members','Active loans','Overdue loans'],vals,['#4f6bed','#159b82','#d18b22','#d65353']): self.card(row,title,val,col)
            cols,rows=self.db.query('SELECT TOP 8 LoanID,Title,MemberName,BorrowDate,DueDate,LoanStatus FROM dbo.vw_LoanDetails ORDER BY BorrowDate DESC, LoanID DESC')
            self.table_panel('Recent loans',cols,rows)
        except Exception as e:
            tk.Label(self.main,text='Cannot load dashboard until SQL Server is connected.\n'+str(e),bg='white',fg='#b42318',font=('Segoe UI',11),justify='left',padx=20,pady=20).pack(fill='x',padx=30,pady=20)
            tk.Button(self.main,text='Connection settings',command=self.connection_info).pack(anchor='w',padx=30)
    def table_panel(self,title,cols,rows,parent=None):
        p=parent or self.main
        box=tk.Frame(p,bg='white',highlightbackground='#e4e9f1',highlightthickness=1); box.pack(fill='both',expand=True,padx=30,pady=12)
        tk.Label(box,text=title,bg='white',fg='#17243b',font=('Segoe UI',13,'bold')).pack(anchor='w',padx=16,pady=12)
        wrap=tk.Frame(box,bg='white'); wrap.pack(fill='both',expand=True,padx=12,pady=(0,12))
        tree=ttk.Treeview(wrap,columns=cols,show='headings')
        vs=ttk.Scrollbar(wrap,orient='vertical',command=tree.yview); hs=ttk.Scrollbar(wrap,orient='horizontal',command=tree.xview); tree.configure(yscrollcommand=vs.set,xscrollcommand=hs.set)
        for c in cols: tree.heading(c,text=c); tree.column(c,width=max(105,min(220,len(c)*12+40)),anchor='w')
        for r in rows: tree.insert('', 'end', values=[str(v) if v is not None else '' for v in r])
        tree.grid(row=0,column=0,sticky='nsew'); vs.grid(row=0,column=1,sticky='ns'); hs.grid(row=1,column=0,sticky='ew'); wrap.rowconfigure(0,weight=1); wrap.columnconfigure(0,weight=1)
        return tree
    SPECS={
      'Books':('dbo.Books','BookID',['Title','ISBN','AuthorID','CategoryID','Quantity','AvailableCopies','PublishYear']),
      'Members':('dbo.Members','MemberID',['FullName','Email','Phone']),
      'Authors':('dbo.Authors','AuthorID',['AuthorName','Biography']),
      'Categories':('dbo.Categories','CategoryID',['CategoryName']),
      'Librarians':('dbo.Librarians','LibrarianID',['FullName','Email','Username'])}
    def entity(self,name):
        self.clear(); self.header(name+' Management',f'Add, edit, delete and search {name.lower()}')
        table,idcol,fields=self.SPECS[name]; bar=tk.Frame(self.main,bg='#f3f5fa'); bar.pack(fill='x',padx=30)
        search=tk.StringVar(); tk.Entry(bar,textvariable=search,font=('Segoe UI',10),width=32,relief='solid',bd=1).pack(side='left',ipady=7)
        tree_holder={}
        def refresh():
            for w in content.winfo_children(): w.destroy()
            try:
                sql=f'SELECT {idcol}, '+', '.join(fields)+f' FROM {table}'
                if search.get().strip(): sql+=' WHERE '+' OR '.join(f'CAST({f} AS NVARCHAR(4000)) LIKE ?' for f in fields); params=tuple('%'+search.get().strip()+'%' for _ in fields)
                else: params=()
                cols,rows=self.db.query(sql+' ORDER BY '+idcol,params); tree_holder['tree']=self.table_panel(name,cols,rows,content)
            except Exception as e: self.db_error(e)
        ttk.Button(bar,text='Search',command=refresh).pack(side='left',padx=8); ttk.Button(bar,text='Refresh',command=lambda:(search.set(''),refresh())).pack(side='left')
        for label,action in [('Add',lambda:self.edit_record(name,None,refresh)),('Edit selected',lambda:self.edit_selected(name,tree_holder,refresh)),('Delete selected',lambda:self.delete_selected(name,tree_holder,refresh))]: ttk.Button(bar,text=label,command=action).pack(side='right',padx=4)
        content=tk.Frame(self.main,bg='#f3f5fa'); content.pack(fill='both',expand=True); refresh()
    def edit_record(self,name,record,refresh):
        table,idcol,fields=self.SPECS[name]; win=tk.Toplevel(self); win.title(('Edit ' if record else 'Add ')+name); win.configure(bg='white'); win.resizable(False,False)
        vals={}; existing=list(record[1:]) if record else ['']*len(fields)
        for i,(field,val) in enumerate(zip(fields,existing)):
            tk.Label(win,text=field,bg='white',fg='#334155').grid(row=i,column=0,sticky='w',padx=15,pady=7); ent=tk.Entry(win,width=38); ent.grid(row=i,column=1,padx=15,pady=7); ent.insert(0,'' if val is None else str(val)); vals[field]=ent
        def save():
            try:
                data=[vals[f].get().strip() or None for f in fields]
                if any(data[i] is None for i in ([0,1] if name in ('Books','Members','Librarians') else [0])): raise ValueError('Please fill in the required fields.')
                if name=='Books':
                    data[4]=int(data[4]); data[5]=int(data[5]); data[6]=int(data[6]) if data[6] else None
                    if data[4]<0 or data[5]<0 or data[5]>data[4]: raise ValueError('AvailableCopies must be between 0 and Quantity.')
                if record:
                    self.db.execute(f'UPDATE {table} SET '+', '.join(f'{f}=?' for f in fields)+f' WHERE {idcol}=?',tuple(data)+ (record[0],))
                else: self.db.execute(f'INSERT INTO {table} ('+', '.join(fields)+') VALUES ('+', '.join('?' for _ in fields)+')',tuple(data))
                win.destroy(); refresh()
            except Exception as e: self.db_error(e)
        ttk.Button(win,text='Save',command=save).grid(row=len(fields),column=1,sticky='e',padx=15,pady=15)
    def edit_selected(self,name,holder,refresh):
        tree=holder.get('tree'); sel=tree.selection() if tree else []
        if not sel: return messagebox.showinfo('Select record','Select a row first.')
        self.edit_record(name,tree.item(sel[0])['values'],refresh)
    def delete_selected(self,name,holder,refresh):
        tree=holder.get('tree'); sel=tree.selection() if tree else []
        if not sel: return messagebox.showinfo('Select record','Select a row first.')
        row=tree.item(sel[0])['values']; table,idcol,_=self.SPECS[name]
        if messagebox.askyesno('Confirm delete',f'Delete {name[:-1] if name.endswith("s") else name} #{row[0]}?'):
            try: self.db.execute(f'DELETE FROM {table} WHERE {idcol}=?',(row[0],)); refresh()
            except Exception as e: self.db_error(e)
   
    def loans(self):
        self.clear()
        self.header('Borrow / Return', 'Create borrowing transactions and process returns')

        actions = tk.Frame(self.main, bg='#f3f5fa')
        actions.pack(fill='x', padx=30, pady=5)

        content = tk.Frame(self.main, bg='#f3f5fa')
        content.pack(fill='both', expand=True)

        holder = {}

        def refresh():
            for w in content.winfo_children():
                w.destroy()

            try:
                cols, rows = self.db.query(
                    'SELECT LoanID,Title,MemberName,LibrarianName,BorrowDate,DueDate,ReturnDate,LoanStatus,DaysOverdue '
                    'FROM dbo.vw_LoanDetails ORDER BY BorrowDate DESC,LoanID DESC'
                )
                holder['tree'] = self.table_panel(
                    'Loan register', cols, rows, content
                )
            except Exception as e:
                self.db_error(e)

        ttk.Button(
            actions,
            text='Borrow a book',
            command=self.borrow_dialog
        ).pack(side='left', padx=4)

        ttk.Button(
            actions,
            text='Return selected loan',
            command=lambda: self.return_selected(holder)
        ).pack(side='left', padx=4)

        ttk.Button(
            actions,
            text='Refresh',
            command=refresh
        ).pack(side='left', padx=4)
        
        refresh()
    def borrow_dialog(self):
        win=tk.Toplevel(self); win.title('Borrow a book'); win.configure(bg='white'); fields=['Book ID','Member ID','Librarian ID']; entries=[]
        for i,f in enumerate(fields): tk.Label(win,text=f,bg='white').grid(row=i,column=0,padx=12,pady=9,sticky='w'); e=tk.Entry(win,width=28); e.grid(row=i,column=1,padx=12,pady=9); entries.append(e)
        tk.Label(win,text='Due date is set automatically to 14 days.',bg='white',fg='#64748b').grid(row=3,column=0,columnspan=2,padx=12,pady=4)
        def go():
            try:
                bid,mid,lid=map(int,[entries[0].get(),entries[1].get(),entries[2].get()])
                self.db.execute('EXEC dbo.BorrowBook @BookID=?, @MemberID=?, @LibrarianID=?',(bid,mid,lid)); win.destroy(); messagebox.showinfo('Success','Book borrowed successfully.'); self.loans()
            except Exception as e: self.db_error(e)
        ttk.Button(win,text='Confirm borrow',command=go).grid(row=4,column=1,padx=12,pady=12,sticky='e')
    def return_selected(self,holder):
        tree=holder.get('tree'); sel=tree.selection() if tree else []
        if not sel: return messagebox.showinfo('Select loan','Select a loan row first.')
        vals=tree.item(sel[0])['values']; loan_id=vals[0]
        if vals[6]: return messagebox.showinfo('Already returned','This loan has already been returned.')
        if messagebox.askyesno('Confirm return',f'Return loan #{loan_id}?'):
            try: self.db.execute('EXEC dbo.ReturnBook @LoanID=?',(loan_id,)); self.loans()
            except Exception as e: self.db_error(e)
    def reports(self):
        self.clear(); self.header('Reports','Integrated catalogue, loan status and overdue records')
        content=tk.Frame(self.main,bg='#f3f5fa'); content.pack(fill='both',expand=True)
        try:
            cols,rows=self.db.query('SELECT * FROM dbo.vw_LoanSummary'); self.table_panel('Loan summary',cols,rows,content)
            cols,rows=self.db.query("SELECT LoanID,Title,MemberName,MemberEmail,DueDate,DaysOverdue FROM dbo.vw_LoanDetails WHERE LoanStatus=N'Overdue' ORDER BY DaysOverdue DESC"); self.table_panel('Overdue loans',cols,rows,content)
        except Exception as e: self.db_error(e)
    def connection_info(self):
        messagebox.showinfo('Database connection','Edit config.ini next to app.py. Copy config.example.ini to config.ini and enter your SQL Server host, database, username and password. For local Windows authentication set trusted_connection=yes.')

if __name__=='__main__':
    App().mainloop()
