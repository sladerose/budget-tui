import { useState, useMemo } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getBudgetVsActual } from '@/api/reporting';
import { upsertBudget } from '@/api/budgets';
import { getCategories } from '@/api/categories';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import { getFirstDayOfMonth, formatDateToISO, formatMonthYear, addMonths } from '@/lib/date_utils';
import { ChevronLeft, ChevronRight, Save, AlertCircle } from 'lucide-react';
import { toast } from 'sonner';

export function BudgetPage() {
  const queryClient = useQueryClient();
  const [currentMonth, setCurrentMonth] = useState(getFirstDayOfMonth());
  const [editingBudgets, setEditingBudgets] = useState<Record<string, string>>({});

  const monthStr = useMemo(() => formatDateToISO(currentMonth), [currentMonth]);

  const { data: budgetVsActual, isLoading: loadingData } = useQuery({
    queryKey: ['budgetVsActual', monthStr],
    queryFn: () => getBudgetVsActual(monthStr),
  });

  const { data: categories } = useQuery({
    queryKey: ['categories'],
    queryFn: getCategories,
  });

  const upsertMutation = useMutation({
    mutationFn: upsertBudget,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['budgetVsActual', monthStr] });
      toast.success('Budget updated');
    },
    onError: () => {
      toast.error('Failed to update budget');
    },
  });

  const handleMonthChange = (offset: number) => {
    setCurrentMonth(prev => addMonths(prev, offset));
    setEditingBudgets({});
  };

  const handleBudgetChange = (categoryId: string, value: string) => {
    setEditingBudgets(prev => ({ ...prev, [categoryId]: value }));
  };

  const handleSaveBudget = (categoryId: string) => {
    const value = editingBudgets[categoryId];
    if (value === undefined) return;

    const amountCents = Math.round(parseFloat(value) * 100);
    if (isNaN(amountCents)) {
      toast.error('Invalid amount');
      return;
    }

    upsertMutation.mutate({
      category_id: categoryId,
      month: monthStr,
      amount_cents: amountCents,
    });
    
    setEditingBudgets(prev => {
      const next = { ...prev };
      delete next[categoryId];
      return next;
    });
  };

  if (loadingData) {
    return <div className="p-8 max-w-4xl mx-auto animate-pulse bg-card h-96 rounded-xl" />;
  }

  // Combine categories with budget data
  // We want to show ALL categories even if they have no budget yet
  const displayData = (categories ?? []).map(cat => {
    const existing = (budgetVsActual ?? []).find(b => b.category_id === cat.id);
    return {
      id: cat.id,
      name: cat.name,
      budget_cents: existing?.budget_cents ?? 0,
      actual_cents: existing?.actual_cents ?? 0,
      variance_cents: existing?.variance_cents ?? -(existing?.actual_cents ?? 0),
    };
  });

  const totalBudget = displayData.reduce((sum, d) => sum + d.budget_cents, 0);
  const totalActual = displayData.reduce((sum, d) => sum + d.actual_cents, 0);
  const percentUsed = totalBudget > 0 ? (totalActual / totalBudget) * 100 : 0;

  return (
    <div className="max-w-4xl mx-auto px-6 py-8">
      {/* Header & Month Picker */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Category Budgets</h1>
          <p className="text-muted-foreground">Set and track monthly spending targets</p>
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

      {/* Summary Card */}
      <Card className="mb-8 border-emerald-500/20 bg-emerald-500/[0.02]">
        <CardContent className="pt-6">
          <div className="flex flex-col md:flex-row justify-between gap-6">
            <div className="flex-1">
              <p className="text-sm font-medium text-emerald-600 dark:text-emerald-400 mb-1">Total Budget Efficiency</p>
              <div className="flex items-baseline gap-2 mb-2">
                <span className="text-3xl font-bold">R{(totalActual / 100).toLocaleString()}</span>
                <span className="text-muted-foreground text-sm">of R{(totalBudget / 100).toLocaleString()}</span>
              </div>
              <div className="h-2 w-full bg-muted rounded-full overflow-hidden">
                <div 
                  className={`h-full transition-all duration-500 ${percentUsed > 100 ? 'bg-destructive' : 'bg-emerald-500'}`}
                  style={{ width: `${Math.min(percentUsed, 100)}%` }}
                />
              </div>
            </div>
            <div className="flex gap-4 md:border-l md:pl-6">
              <div className="text-center md:text-left">
                <p className="text-xs text-muted-foreground uppercase tracking-wider font-semibold">Remaining</p>
                <p className={`text-xl font-bold ${totalBudget - totalActual < 0 ? 'text-destructive' : 'text-emerald-600'}`}>
                  R{((totalBudget - totalActual) / 100).toLocaleString()}
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Categories List */}
      <div className="grid gap-4">
        {displayData.map((item) => {
          const itemPercent = item.budget_cents > 0 ? (item.actual_cents / item.budget_cents) * 100 : 0;
          const isOver = item.budget_cents > 0 && item.actual_cents > item.budget_cents;
          const isNear = !isOver && item.budget_cents > 0 && itemPercent > 85;
          const isEditing = editingBudgets[item.id] !== undefined;
          
          return (
            <Card key={item.id} className="overflow-hidden">
              <CardContent className="p-0">
                <div className="p-4 flex flex-col md:flex-row md:items-center justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <h3 className="font-semibold truncate">{item.name}</h3>
                      {isOver && <AlertCircle className="h-4 w-4 text-destructive" />}
                    </div>
                    <div className="flex items-baseline gap-2 text-sm">
                      <span className="font-medium">R{(item.actual_cents / 100).toLocaleString()}</span>
                      <span className="text-muted-foreground">spent</span>
                    </div>
                  </div>

                  <div className="flex flex-col items-end gap-1.5 min-w-[200px]">
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-muted-foreground font-medium uppercase tracking-tighter">Budget:</span>
                      {isEditing ? (
                        <div className="flex items-center gap-1">
                          <Input
                            type="number"
                            className="h-8 w-24 text-right px-2 py-0"
                            value={editingBudgets[item.id]}
                            onChange={(e) => handleBudgetChange(item.id, e.target.value)}
                            autoFocus
                          />
                          <Button size="icon" variant="ghost" className="h-8 w-8 text-emerald-600" onClick={() => handleSaveBudget(item.id)}>
                            <Save className="h-4 w-4" />
                          </Button>
                        </div>
                      ) : (
                        <Button 
                          variant="ghost" 
                          className="h-8 px-2 font-bold hover:bg-muted"
                          onClick={() => handleBudgetChange(item.id, (item.budget_cents / 100).toString())}
                        >
                          R{(item.budget_cents / 100).toLocaleString()}
                        </Button>
                      )}
                    </div>
                    <div className="w-full h-1.5 bg-muted rounded-full overflow-hidden">
                      <div 
                        className={`h-full transition-all duration-500 ${isOver ? 'bg-destructive' : isNear ? 'bg-amber-500' : 'bg-emerald-500'}`}
                        style={{ width: `${Math.min(itemPercent || (item.actual_cents > 0 ? 100 : 0), 100)}%` }}
                      />
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
