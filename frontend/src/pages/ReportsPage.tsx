import { useState, useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { getBudgetVsActual, getIncomeVsExpenses, getNetWorthHistory, getCashFlowHistory, getSpendingTrends } from '@/api/reporting';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { getFirstDayOfMonth, formatDateToISO, formatMonthYear, addMonths } from '@/lib/date_utils';
import { ChevronLeft, ChevronRight, TrendingUp, Wallet, ArrowDownRight, ArrowUpRight } from 'lucide-react';
import { 
  PieChart, Pie, Cell, ResponsiveContainer, Tooltip as RechartsTooltip, 
  XAxis, YAxis, CartesianGrid, Legend, 
  AreaChart, Area, BarChart, Bar
} from 'recharts';
import { 
  Select, 
  SelectContent, 
  SelectItem, 
  SelectTrigger, 
  SelectValue 
} from '@/components/ui/select';

const COLORS = ['#10b981', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#f97316'];

export function ReportsPage() {
  const [currentMonth, setCurrentMonth] = useState(getFirstDayOfMonth());
  const monthStr = useMemo(() => formatDateToISO(currentMonth), [currentMonth]);

  const { data: budgetVsActual } = useQuery({
    queryKey: ['budgetVsActual', monthStr],
    queryFn: () => getBudgetVsActual(monthStr),
  });

  const { data: incomeVsExpenses } = useQuery({
    queryKey: ['incomeVsExpenses', monthStr],
    queryFn: () => getIncomeVsExpenses(monthStr),
  });

  const { data: netWorthHistory } = useQuery({
    queryKey: ['netWorthHistory'],
    queryFn: () => getNetWorthHistory(12),
  });

  const { data: cashFlowHistory } = useQuery({
    queryKey: ['cashFlowHistory'],
    queryFn: () => getCashFlowHistory(6),
  });

  const [selectedCategoryId, setSelectedCategoryId] = useState<string | null>(null);
  const [selectedCategoryName, setSelectedCategoryName] = useState<string>('');

  const { data: categoryTrends } = useQuery({
    queryKey: ['categoryTrends', selectedCategoryId],
    queryFn: () => getSpendingTrends(selectedCategoryId!, 6),
    enabled: !!selectedCategoryId,
  });

  const handleMonthChange = (offset: number) => {
    setCurrentMonth(prev => addMonths(prev, offset));
  };

  // Pie chart data: Spending by category (exclude categories with 0 actual spending)
  const pieData = (budgetVsActual ?? [])
    .filter(item => item.actual_cents > 0)
    .map(item => ({
      name: item.category_name,
      value: item.actual_cents / 100,
    }));

  // Cash Flow History data
  const cfData = (cashFlowHistory ?? []).map(item => ({
    month: formatMonthYear(new Date(item.month)),
    income: item.income_cents / 100,
    expenses: item.expenses_cents / 100,
  }));

  // Net worth history data (Assets vs Liabilities stack)
  const nwData = (netWorthHistory ?? []).map(item => ({
    month: formatMonthYear(new Date(item.month)),
    assets: item.assets_cents / 100,
    liabilities: item.liabilities_cents / 100,
    netWorth: item.net_worth_cents / 100,
  }));

  // Category trend data
  const trendData = (categoryTrends ?? []).map(item => ({
    month: formatMonthYear(new Date(item.month)),
    amount: item.amount_cents / 100,
  }));

  const currentNW = nwData.length > 0 ? nwData[nwData.length - 1] : null;

  const handleCategorySelect = (id: string, name: string) => {
    setSelectedCategoryId(id);
    setSelectedCategoryName(name);
  };

  return (
    <div className="max-w-6xl mx-auto px-6 py-8">
      {/* Header & Month Picker */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Financial Reports</h1>
          <p className="text-muted-foreground">Analyze your spending patterns and net worth</p>
        </div>
        
        <div className="flex items-center gap-2 bg-muted/30 p-1 rounded-lg border">
          <Button variant="ghost" size="icon" onClick={() => handleMonthChange(-1)}>
            <ChevronLeft className="h-4 w-4" />
          </Button>
          <div className="min-w-32 text-center font-medium">
            {formatMonthYear(currentMonth)}
          </div>
          <Button variant="ghost" size="icon" onClick={() => handleMonthChange(1)}>
            <ChevronRight className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* Summary Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between gap-2 mb-2">
              <p className="text-sm font-medium text-muted-foreground">Total Income</p>
              <ArrowUpRight className="h-4 w-4 text-emerald-500" />
            </div>
            <div className="text-2xl font-bold">R{( (incomeVsExpenses?.income_cents ?? 0) / 100).toLocaleString()}</div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between gap-2 mb-2">
              <p className="text-sm font-medium text-muted-foreground">Total Expenses</p>
              <ArrowDownRight className="h-4 w-4 text-destructive" />
            </div>
            <div className="text-2xl font-bold">R{( (incomeVsExpenses?.expenses_cents ?? 0) / 100).toLocaleString()}</div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="pt-6">
            <div className="flex items-center justify-between gap-2 mb-2">
              <p className="text-sm font-medium text-muted-foreground">Net Savings</p>
              <TrendingUp className="h-4 w-4 text-primary" />
            </div>
            <div className={`text-2xl font-bold ${ (incomeVsExpenses?.net_savings_cents ?? 0) < 0 ? 'text-destructive' : 'text-emerald-600'}`}>
              R{( (incomeVsExpenses?.net_savings_cents ?? 0) / 100).toLocaleString()}
            </div>
          </CardContent>
        </Card>
        <Card className="bg-primary/5 border-primary/20">
          <CardContent className="pt-6">
            <div className="flex items-center justify-between gap-2 mb-2">
              <p className="text-sm font-medium text-primary">Current Net Worth</p>
              <Wallet className="h-4 w-4 text-primary" />
            </div>
            <div className="text-2xl font-bold">
              {currentNW ? `R${currentNW.netWorth.toLocaleString()}` : '--'}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        
        {/* Spending by Category - Pie */}
        <Card className="lg:col-span-5">
          <CardHeader>
            <CardTitle className="text-lg">Spending by Category</CardTitle>
          </CardHeader>
          <CardContent className="h-[350px]">
            {pieData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={5}
                    dataKey="value"
                    onClick={(data) => {
                      const cat = (budgetVsActual ?? []).find(b => b.category_name === data.name);
                      if (cat) handleCategorySelect(cat.category_id, cat.category_name);
                    }}
                    style={{ cursor: 'pointer' }}
                  >
                    {pieData.map((_, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} stroke="transparent" />
                    ))}
                  </Pie>
                    <RechartsTooltip 
                      // eslint-disable-next-line @typescript-eslint/no-explicit-any
                      formatter={(val: any) => `R${Number(val || 0).toLocaleString()}`} 
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                    />
                  <Legend layout="horizontal" verticalAlign="bottom" align="center" />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-muted-foreground italic">
                No spending data for this month
              </div>
            )}
          </CardContent>
        </Card>

        {/* Net Worth History - Area */}
        <Card className="lg:col-span-7">
          <CardHeader>
            <CardTitle className="text-lg">Net Worth History</CardTitle>
          </CardHeader>
          <CardContent className="h-[350px]">
            {nwData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={nwData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorAssets" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.1}/>
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                    </linearGradient>
                    <linearGradient id="colorLiabilities" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ef4444" stopOpacity={0.1}/>
                      <stop offset="95%" stopColor="#ef4444" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="month" hide />
                  <YAxis hide />
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" />
                    <RechartsTooltip 
                      // eslint-disable-next-line @typescript-eslint/no-explicit-any
                      formatter={(val: any) => `R${Number(val || 0).toLocaleString()}`} 
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                    />
                  <Area type="monotone" dataKey="assets" stroke="#10b981" fillOpacity={1} fill="url(#colorAssets)" strokeWidth={2} />
                  <Area type="monotone" dataKey="liabilities" stroke="#ef4444" fillOpacity={1} fill="url(#colorLiabilities)" strokeWidth={2} />
                  <Legend verticalAlign="top" align="right" height={36}/>
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-muted-foreground italic">
                Insufficient data for net worth history
              </div>
            )}
          </CardContent>
        </Card>

        {/* Cash Flow - Bar */}
        <Card className="lg:col-span-12">
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle className="text-lg">Historical Cash Flow (Income vs Expenses)</CardTitle>
          </CardHeader>
          <CardContent className="h-[300px]">
            {cfData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={cfData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f0f0f0" />
                  <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fontSize: 12 }} />
                  <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 12 }} tickFormatter={(val) => `R${(val/1000).toFixed(0)}k`} />
                    <RechartsTooltip 
                      // eslint-disable-next-line @typescript-eslint/no-explicit-any
                      formatter={(val: any) => `R${Number(val || 0).toLocaleString()}`} 
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                    />
                  <Legend verticalAlign="top" align="right" iconType="circle" />
                  <Bar dataKey="income" fill="#10b981" radius={[4, 4, 0, 0]} name="Income" />
                  <Bar dataKey="expenses" fill="#ef4444" radius={[4, 4, 0, 0]} name="Expenses" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-muted-foreground italic">
                Insufficient data for cash flow history
              </div>
            )}
          </CardContent>
        </Card>

        {/* Category Trends - Area */}
        <Card className="lg:col-span-12">
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle className="text-lg">Category Spending Trends</CardTitle>
              <p className="text-sm text-muted-foreground">
                {selectedCategoryName ? `Showing history for ${selectedCategoryName}` : 'Select a category to view trend'}
              </p>
            </div>
            <div className="w-64">
              <Select 
                value={selectedCategoryId || ''} 
                onValueChange={(val) => {
                  const cat = (budgetVsActual ?? []).find(b => b.category_id === val);
                  if (cat) handleCategorySelect(cat.category_id, cat.category_name);
                }}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select Category" />
                </SelectTrigger>
                <SelectContent>
                  {(budgetVsActual ?? []).map(cat => (
                    <SelectItem key={cat.category_id} value={cat.category_id}>
                      {cat.category_name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </CardHeader>
          <CardContent className="h-[300px]">
            {selectedCategoryId ? (
              trendData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={trendData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <defs>
                      <linearGradient id="colorTrend" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.1}/>
                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <XAxis dataKey="month" axisLine={false} tickLine={false} tick={{ fontSize: 12 }} />
                    <YAxis axisLine={false} tickLine={false} tick={{ fontSize: 12 }} tickFormatter={(val) => `R${val.toLocaleString()}`} />
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f0f0f0" />
                    <RechartsTooltip 
                      // eslint-disable-next-line @typescript-eslint/no-explicit-any
                      formatter={(val: any) => `R${Number(val || 0).toLocaleString()}`}
                      labelStyle={{ fontWeight: 'bold' }}
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                    />
                    <Area type="monotone" dataKey="amount" stroke="#3b82f6" fillOpacity={1} fill="url(#colorTrend)" strokeWidth={2} name="Spending" />
                  </AreaChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex items-center justify-center h-full text-muted-foreground italic">
                  No historical data for this category
                </div>
              )
            ) : (
              <div className="flex items-center justify-center h-full text-muted-foreground italic">
                Select a category above or click a slice in the pie chart
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
