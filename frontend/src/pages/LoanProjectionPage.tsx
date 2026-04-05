import { useState, useMemo, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getLoanDetails, upsertLoanDetails, getLoanSchedule } from '@/api/loans';
import type { LoanCreate } from '@/types/loan';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { 
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, 
  ResponsiveContainer
} from 'recharts';
import { ChevronLeft, Save, TrendingDown, Calendar, Percent, Wallet, Info } from 'lucide-react';
import { toast } from 'sonner';

export function LoanProjectionPage() {
  const { accountId } = useParams<{ accountId: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [extraPayment, setExtraPayment] = useState<number>(0);
  const isInitialized = useRef(false);

  // Form State
  const [formData, setFormData] = useState({
    interest_rate: '',
    initial_principal: '',
    term_months: '',
    monthly_payment: '',
    start_date: ''
  });

  const { data: loan, isLoading: loadingLoan } = useQuery({
    queryKey: ['loan', accountId],
    queryFn: () => getLoanDetails(accountId!),
    enabled: !!accountId,
    retry: false,
  });

  useEffect(() => {
    if (loan && !isInitialized.current) {
      setFormData({
        interest_rate: loan.interest_rate.toString(),
        initial_principal: (loan.initial_principal_cents / 100).toString(),
        term_months: loan.term_months.toString(),
        monthly_payment: (loan.monthly_payment_cents / 100).toString(),
        start_date: loan.start_date
      });
      // eslint-disable-next-line react-hooks/exhaustive-deps
      isInitialized.current = true;
    }
  }, [loan]);

  const { data: schedule } = useQuery({
    queryKey: ['loanSchedule', accountId, extraPayment],
    queryFn: () => getLoanSchedule(accountId!, extraPayment * 100),
    enabled: !!accountId && !!loan,
  });

  const { data: baseSchedule } = useQuery({
    queryKey: ['loanSchedule', accountId, 0],
    queryFn: () => getLoanSchedule(accountId!, 0),
    enabled: !!accountId && !!loan,
  });

  const mutation = useMutation({
    mutationFn: (data: LoanCreate) => upsertLoanDetails(accountId!, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['loan', accountId] });
      queryClient.invalidateQueries({ queryKey: ['loanSchedule', accountId] });
      toast.success('Loan settings saved');
    },
    onError: () => {
      toast.error('Failed to save loan settings');
    }
  });

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    mutation.mutate({
      interest_rate: parseFloat(formData.interest_rate),
      initial_principal_cents: Math.round(parseFloat(formData.initial_principal) * 100),
      term_months: parseInt(formData.term_months),
      monthly_payment_cents: Math.round(parseFloat(formData.monthly_payment) * 100),
      start_date: formData.start_date
    });
  };

  const chartData = useMemo(() => {
    if (!schedule) return [];
    return schedule.map(row => ({
      month: row.month,
      displayMonth: new Date(row.month).toLocaleDateString(undefined, { month: 'short', year: '2-digit' }),
      balance: row.balance_cents / 100,
      interest: row.interest_cents / 100,
      isProjection: row.is_projection
    }));
  }, [schedule]);

  const payoffDate = useMemo(() => {
     if (!schedule || schedule.length === 0) return null;
     return new Date(schedule[schedule.length - 1].month).toLocaleDateString(undefined, { 
        month: 'long', 
        year: 'numeric' 
     });
  }, [schedule]);

  const totalInterest = useMemo(() => {
    if (!schedule) return 0;
    return schedule
        .filter(r => r.is_projection)
        .reduce((sum, r) => sum + r.interest_cents, 0) / 100;
  }, [schedule]);

  const baseInterest = useMemo(() => {
    if (!baseSchedule) return 0;
    return baseSchedule
        .filter(r => r.is_projection)
        .reduce((sum, r) => sum + r.interest_cents, 0) / 100;
  }, [baseSchedule]);

  const interestSaved = Math.max(0, baseInterest - totalInterest);

  if (loadingLoan) return <div className="p-8 animate-pulse bg-card h-96 rounded-xl max-w-6xl mx-auto" />;

  return (
    <div className="max-w-6xl mx-auto px-6 py-8">
      {/* Header */}
      <div className="flex items-center gap-4 mb-8">
        <Button variant="ghost" size="icon" onClick={() => navigate(-1)}>
          <ChevronLeft className="h-4 w-4" />
        </Button>
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Loan Amortization & Projection</h1>
          <p className="text-muted-foreground">Model payoff scenarios and track debt reduction</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Settings Form */}
        <Card className="lg:col-span-4">
          <CardHeader>
            <CardTitle className="text-lg">Loan Details</CardTitle>
            <CardDescription>Enter your contractual loan terms</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSave} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="interest_rate">Annual Interest Rate (%)</Label>
                <div className="relative">
                    <Percent className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" />
                    <Input 
                        id="interest_rate" 
                        className="pl-9" 
                        value={formData.interest_rate} 
                        onChange={e => setFormData({...formData, interest_rate: e.target.value})}
                    />
                </div>
              </div>
              <div className="space-y-2">
                <Label htmlFor="monthly_payment">Monthly Payment (Rand)</Label>
                <div className="relative">
                    <Wallet className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground" />
                    <Input 
                        id="monthly_payment" 
                        className="pl-9" 
                        value={formData.monthly_payment}
                        onChange={e => setFormData({...formData, monthly_payment: e.target.value})}
                    />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                    <Label htmlFor="term">Term (Months)</Label>
                    <Input 
                        id="term" 
                        type="number"
                        value={formData.term_months}
                        onChange={e => setFormData({...formData, term_months: e.target.value})}
                    />
                </div>
                <div className="space-y-2">
                    <Label htmlFor="start_date">Start Date</Label>
                    <Input 
                        id="start_date" 
                        type="date"
                        value={formData.start_date}
                        onChange={e => setFormData({...formData, start_date: e.target.value})}
                    />
                </div>
              </div>
              <div className="space-y-2">
                <Label htmlFor="principal">Initial Principal (Rand)</Label>
                <Input 
                    id="principal" 
                    value={formData.initial_principal}
                    onChange={e => setFormData({...formData, initial_principal: e.target.value})}
                />
              </div>
              <Button type="submit" className="w-full gap-2" disabled={mutation.isPending}>
                <Save className="h-4 w-4" />
                {mutation.isPending ? 'Saving...' : 'Save Settings'}
              </Button>
            </form>
          </CardContent>
        </Card>

        {/* Projection Chart & Scenarios */}
        <div className="lg:col-span-8 space-y-8">
          
          {/* Summary Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Card className="bg-primary/[0.03] border-primary/20">
                <CardContent className="pt-6">
                    <div className="flex items-center gap-2 text-primary mb-2">
                        <Calendar className="h-4 w-4" />
                        <span className="text-sm font-medium">Projected Payoff</span>
                    </div>
                    <div className="text-2xl font-bold">{payoffDate || 'Set Loan Terms'}</div>
                </CardContent>
            </Card>
            <Card className="bg-emerald-500/[0.03] border-emerald-500/20">
                <CardContent className="pt-6">
                    <div className="flex items-center gap-2 text-emerald-600 mb-2">
                        <TrendingDown className="h-4 w-4" />
                        <span className="text-sm font-medium">Interest Payable</span>
                    </div>
                    <div className="text-2xl font-bold">R{totalInterest.toLocaleString()}</div>
                </CardContent>
            </Card>
          </div>

          {/* Chart */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
                <div>
                    <CardTitle className="text-lg">Balance Projection</CardTitle>
                    <CardDescription>Historical snapshots vs mathematical projection</CardDescription>
                </div>
                <div className="flex items-center gap-4 text-xs">
                    <div className="flex items-center gap-1">
                        <div className="w-3 h-3 bg-primary rounded-sm opacity-20" />
                        <span>Projection</span>
                    </div>
                    <div className="flex items-center gap-1">
                        <div className="w-3 h-3 bg-primary rounded-sm" />
                        <span>History</span>
                    </div>
                </div>
            </CardHeader>
            <CardContent className="h-[400px] pt-4">
               {chartData.length > 0 ? (
                 <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={chartData}>
                        <defs>
                            <linearGradient id="colorBalance" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.1}/>
                                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                            </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E2E8F0" />
                        <XAxis 
                            dataKey="displayMonth" 
                            interval={Math.ceil(chartData.length / 10)}
                            tick={{ fontSize: 11 }}
                        />
                        <YAxis 
                            tick={{ fontSize: 11 }}
                            tickFormatter={(val) => `R${(val/1000).toFixed(0)}k`}
                        />
                        <RechartsTooltip 
                            // eslint-disable-next-line @typescript-eslint/no-explicit-any
                            formatter={(val: any) => `R${Number(val || 0).toLocaleString()}`}
                            labelStyle={{ fontWeight: 'bold' }}
                            contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 12px rgba(0,0,0,0.1)' }}
                        />
                        <Area 
                            type="monotone" 
                            dataKey="balance" 
                            stroke="#3b82f6" 
                            strokeWidth={2}
                            fillOpacity={1} 
                            fill="url(#colorBalance)" 
                            animationDuration={1000}
                        />
                    </AreaChart>
                 </ResponsiveContainer>
               ) : (
                <div className="flex flex-col items-center justify-center h-full text-muted-foreground gap-4">
                    <Info className="h-12 w-12 opacity-20" />
                    <p className="italic">Enter loan details to view projection</p>
                </div>
               )}
            </CardContent>
          </Card>

          {/* Scenario Tool [LOAN-04] */}
          {loan && (
            <Card className="border-emerald-500/30">
                <CardHeader>
                    <CardTitle className="text-lg flex items-center gap-2">
                        <TrendingDown className="h-5 w-5 text-emerald-600" />
                        "What-If" Scenario Modelling
                    </CardTitle>
                    <CardDescription>See how extra repayments impact your payoff date and interest savings</CardDescription>
                </CardHeader>
                <CardContent>
                    <div className="flex flex-col md:flex-row items-center gap-8">
                        <div className="flex-1 w-full space-y-4">
                            <Label htmlFor="extra_payment">Extra Monthly Repayment (Rand)</Label>
                            <Input 
                                id="extra_payment"
                                type="range"
                                min="0"
                                max="20000"
                                step="500"
                                value={extraPayment}
                                onChange={e => setExtraPayment(parseInt(e.target.value))}
                                className="h-2 bg-emerald-100 rounded-lg appearance-none cursor-pointer accent-emerald-600"
                            />
                            <div className="flex justify-between text-xs text-muted-foreground font-medium">
                                <span>R0</span>
                                <span className="text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-100">R{extraPayment.toLocaleString()} / month extra</span>
                                <span>R20,000</span>
                            </div>
                        </div>
                        <div className="w-full md:w-64 bg-emerald-500/5 rounded-xl p-4 border border-emerald-500/10">
                            <p className="text-xs font-semibold text-emerald-700 uppercase tracking-wider mb-2">Potential Savings</p>
                            <div className="space-y-1">
                                <p className="text-sm text-muted-foreground">Approx. Interest Saved:</p>
                                <p className="text-xl font-bold text-emerald-600">
                                    {interestSaved > 0 ? `R${interestSaved.toLocaleString()}` : '--'}
                                </p>
                            </div>
                        </div>
                    </div>
                </CardContent>
            </Card>
          )}

        </div>
      </div>
    </div>
  );
}
