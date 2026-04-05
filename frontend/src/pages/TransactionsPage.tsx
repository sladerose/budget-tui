import { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  getTransactions, 
  updateTransaction
} from '@/api/transactions';
import type { TransactionRead } from '@/api/transactions';
import { listAccounts } from '@/api/accounts';
import { getCategories, createCategory } from '@/api/categories';
import { replaceSplits, type TransactionSplitCreate } from '@/api/transaction_splits';
import { formatZAR, cn } from '@/lib/utils';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent } from '@/components/ui/card';
import { 
  Search, 
  Filter, 
  Loader2, 
  Plus, 
  ChevronRight, 
  ChevronDown,
  Save,
  X
} from 'lucide-react';
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"
import { Button } from '@/components/ui/button';
import { CategoryPicker } from '@/components/CategoryPicker';
import { toast } from 'sonner';

const PAGE_SIZE = 50;

export function TransactionsPage() {
  const queryClient = useQueryClient();
  
  // Filter state
  const [search, setSearch] = useState('');
  const [accountId, setAccountId] = useState<string>('all');
  const [categoryId, setCategoryId] = useState<string>('all');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  
  // Pagination state
  const [offset, setOffset] = useState(0);
  const [allTransactions, setAllTransactions] = useState<TransactionRead[]>([]);
  const [hasMore, setHasMore] = useState(false);

  // UI state
  const [expandedRows, setExpandedRows] = useState<Set<string>>(new Set());
  const [editingSplitRow, setEditingSplitRow] = useState<string | null>(null);

  // Reset pagination when filters change
  useEffect(() => {
    setOffset(0);
    setAllTransactions([]);
  }, [search, accountId, categoryId, startDate, endDate]);

  // Queries
  const { data: newPage, isLoading: isTransactionsLoading, isFetching } = useQuery({
    queryKey: ['transactions', accountId, categoryId, search, startDate, endDate, offset],
    queryFn: () => getTransactions({ 
      account_id: accountId === 'all' ? undefined : accountId,
      category_id: categoryId === 'all' ? undefined : categoryId,
      search: search || undefined,
      start_date: startDate || undefined,
      end_date: endDate || undefined,
      limit: PAGE_SIZE,
      offset: offset
    }),
  });

  // Append new page to accumulated list
  useEffect(() => {
    if (newPage) {
      setAllTransactions(prev => offset === 0 ? newPage : [...prev, ...newPage]);
      setHasMore(newPage.length === PAGE_SIZE);
    }
  }, [newPage, offset]);

  const { data: accounts } = useQuery({
    queryKey: ['accounts'],
    queryFn: listAccounts,
  });

  const { data: categories } = useQuery({
    queryKey: ['categories'],
    queryFn: getCategories,
  });

  // Mutations
  const updateCategoryMutation = useMutation({
    mutationFn: ({ id, categoryId }: { id: string, categoryId: string | null }) => 
      updateTransaction(id, { category_id: categoryId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transactions'] });
      toast.success('Category updated');
    },
  });

  const saveSplitsMutation = useMutation({
    mutationFn: ({ id, splits }: { id: string, splits: TransactionSplitCreate[] }) => 
      replaceSplits(id, splits),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transactions'] });
      setEditingSplitRow(null);
      toast.success('Splits saved');
    },
    onError: (error: any) => {
      const msg = error.response?.data?.detail || 'Could not save splits';
      toast.error(msg);
    }
  });

  const handleCategoryChange = (transactionId: string, newCategoryId: string) => {
    updateCategoryMutation.mutate({ 
      id: transactionId, 
      categoryId: newCategoryId === 'none' ? null : newCategoryId 
    });
  };

  const toggleRow = (id: string) => {
    setExpandedRows(prev => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  return (
    <div className="container mx-auto py-10 space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Transactions</h1>
          <p className="text-muted-foreground">
            Manage and categorise your household spending.
          </p>
        </div>
      </div>

      {/* Filters */}
      <Card className="bg-muted/50 border-none shadow-none">
        <CardContent className="pt-6">
          <div className="grid gap-4 md:grid-cols-6 items-end">
            <div className="md:col-span-2 space-y-2">
              <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Search</label>
              <div className="relative">
                <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder="Description keyword..."
                  className="pl-8 bg-background"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Account</label>
              <Select value={accountId} onValueChange={(val) => val && setAccountId(val)}>
                <SelectTrigger className="bg-background">
                  <SelectValue placeholder="All Accounts" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Accounts</SelectItem>
                  {Array.isArray(accounts) && accounts.map((acc) => (
                    <SelectItem key={acc.id} value={acc.id}>
                      {acc.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">Category</label>
              <Select value={categoryId} onValueChange={(val) => val && setCategoryId(val)}>
                <SelectTrigger className="bg-background">
                  <SelectValue placeholder="All Categories" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Categories</SelectItem>
                  {Array.isArray(categories) && categories.map((cat) => (
                    <SelectItem key={cat.id} value={cat.id}>
                      {cat.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">From</label>
              <Input 
                type="date" 
                className="bg-background" 
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
              />
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">To</label>
              <Input 
                type="date" 
                className="bg-background" 
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
              />
            </div>
          </div>
          
          <div className="mt-4 flex items-center justify-between">
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <Filter className="h-4 w-4" />
              <span>{allTransactions.length} transactions showing</span>
              {isFetching && <Loader2 className="h-3 w-3 animate-spin" />}
            </div>
            
            <AddCategoryButton onCreated={() => queryClient.invalidateQueries({ queryKey: ['categories'] })} />
          </div>
        </CardContent>
      </Card>

      {/* List */}
      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-[40px]"></TableHead>
                <TableHead className="w-[120px]">Date</TableHead>
                <TableHead>Description</TableHead>
                <TableHead>Account</TableHead>
                <TableHead>Category</TableHead>
                <TableHead className="text-right">Amount</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isTransactionsLoading && offset === 0 ? (
                <TableRow>
                  <TableCell colSpan={6} className="h-24 text-center">
                    <div className="flex items-center justify-center gap-2">
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span>Loading transactions...</span>
                    </div>
                  </TableCell>
                </TableRow>
              ) : allTransactions.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={6} className="h-24 text-center text-muted-foreground">
                    No transactions found. Try adjusting your filters.
                  </TableCell>
                </TableRow>
              ) : (
                allTransactions.map((transaction) => (
                  <TransactionRow 
                    key={transaction.id}
                    transaction={transaction}
                    accounts={accounts || []}
                    categories={categories || []}
                    onCategoryChange={handleCategoryChange}
                    isUpdateLoading={updateCategoryMutation.isPending && updateCategoryMutation.variables?.id === transaction.id}
                    isExpanded={expandedRows.has(transaction.id)}
                    onToggleExpand={() => toggleRow(transaction.id)}
                    isEditingSplits={editingSplitRow === transaction.id}
                    onEditSplits={() => setEditingSplitRow(transaction.id)}
                    onCancelEditSplits={() => setEditingSplitRow(null)}
                    onSaveSplits={(splits) => saveSplitsMutation.mutate({ id: transaction.id, splits })}
                    isSavingSplits={saveSplitsMutation.isPending && saveSplitsMutation.variables?.id === transaction.id}
                  />
                ))
              )}
            </TableBody>
          </Table>
          
          {hasMore && (
            <div className="p-4 flex justify-center border-t">
              <Button 
                variant="outline" 
                onClick={() => setOffset(prev => prev + PAGE_SIZE)}
                disabled={isFetching}
              >
                {isFetching ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Loading...
                  </>
                ) : (
                  "Load 50 more"
                )}
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

interface TransactionRowProps {
  transaction: TransactionRead;
  accounts: any[];
  categories: any[];
  onCategoryChange: (id: string, catId: string) => void;
  isUpdateLoading: boolean;
  isExpanded: boolean;
  onToggleExpand: () => void;
  isEditingSplits: boolean;
  onEditSplits: () => void;
  onCancelEditSplits: () => void;
  onSaveSplits: (splits: TransactionSplitCreate[]) => void;
  isSavingSplits: boolean;
}

function TransactionRow({ 
  transaction, 
  accounts, 
  categories, 
  onCategoryChange, 
  isUpdateLoading,
  isExpanded,
  onToggleExpand,
  isEditingSplits,
  onEditSplits,
  onCancelEditSplits,
  onSaveSplits,
  isSavingSplits
}: TransactionRowProps) {
  const account = accounts.find(a => a.id === transaction.account_id);
  const isLoan = account?.account_type === 'LOAN';
  const hasSplits = transaction.splits.length > 0;
  
  return (
    <>
      <TableRow className={cn("group", isExpanded && "bg-muted/10 border-b-0")}>
        <TableCell>
          {(isLoan || hasSplits) && (
            <Button 
              variant="ghost" 
              size="icon" 
              className={cn("h-6 w-6 p-0", hasSplits && "text-primary")} 
              onClick={onToggleExpand}
            >
              {isExpanded ? <ChevronDown className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
            </Button>
          )}
        </TableCell>
        <TableCell className="font-medium text-muted-foreground whitespace-nowrap">
          {new Date(transaction.date).toLocaleDateString(undefined, { 
            month: 'short', 
            day: 'numeric',
            year: 'numeric'
          })}
        </TableCell>
        <TableCell>
          <div className="flex flex-col">
            <span className="font-semibold">{transaction.description}</span>
          </div>
        </TableCell>
        <TableCell>
          <Badge variant="outline" className="bg-muted font-normal border-none">
            {account?.name || 'Unknown'}
          </Badge>
        </TableCell>
        <TableCell>
          <CategoryPicker 
            value={transaction.category_id || ''}
            categories={categories}
            onChange={(val) => onCategoryChange(transaction.id, val)}
            isLoading={isUpdateLoading}
          />
        </TableCell>
        <TableCell className={cn(
          "text-right font-bold tabular-nums",
          transaction.type === 'DEBIT' ? "text-rose-600" : "text-emerald-600"
        )}>
          {transaction.type === 'DEBIT' ? '-' : '+'}
          {formatZAR(transaction.amount_cents)}
        </TableCell>
      </TableRow>
      
      {isExpanded && (
        <>
          {transaction.splits.map((split) => {
            const splitCat = categories.find(c => c.id === split.category_id);
            return (
              <TableRow key={split.id} className="bg-muted/30 border-y-0">
                <TableCell></TableCell>
                <TableCell></TableCell>
                <TableCell className="pl-8 text-sm text-muted-foreground italic">
                  {split.memo || 'Split'}
                </TableCell>
                <TableCell></TableCell>
                <TableCell className="text-sm text-muted-foreground">
                  {splitCat?.name || 'Uncategorised'}
                </TableCell>
                <TableCell className="text-right font-medium tabular-nums text-muted-foreground">
                  {formatZAR(split.amount_cents)}
                </TableCell>
              </TableRow>
            );
          })}
          
          {isEditingSplits ? (
            <SplitEntryForm 
              totalCents={Math.abs(transaction.amount_cents)}
              onSave={onSaveSplits}
              onCancel={onCancelEditSplits}
              isLoading={isSavingSplits}
              categories={categories}
              existingSplits={transaction.splits}
            />
          ) : (
            <TableRow className="bg-muted/30">
              <TableCell></TableCell>
              <TableCell></TableCell>
              <TableCell colSpan={4} className="pl-8 py-2">
                <Button variant="ghost" size="sm" className="h-8 gap-2 text-xs" onClick={onEditSplits}>
                  {hasSplits ? "Edit splits" : "Add interest/principal split"}
                  <Plus className="h-3 w-3" />
                </Button>
              </TableCell>
            </TableRow>
          )}
          
          {/* Spacer row to finish the expanded block visually */}
          <TableRow className="bg-muted/10 border-t-0 h-2">
            <TableCell colSpan={6}></TableCell>
          </TableRow>
        </>
      )}
    </>
  );
}

function SplitEntryForm({ 
  totalCents, 
  onSave, 
  onCancel, 
  isLoading, 
  categories,
  existingSplits
}: { 
  totalCents: number, 
  onSave: (splits: TransactionSplitCreate[]) => void,
  onCancel: () => void,
  isLoading: boolean,
  categories: any[],
  existingSplits: any[]
}) {
  // Common categories for loan splits (hardcoded keywords for lookup)
  const interestCat = categories.find(c => c.name.toLowerCase().includes('interest'))?.id || '';
  const principalCat = categories.find(c => c.name.toLowerCase().includes('principal'))?.id || '';

  const [interestCents, setInterestCents] = useState(
    existingSplits.find(s => s.memo?.toLowerCase().includes('interest'))?.amount_cents || 0
  );
  const [principalCents, setPrincipalCents] = useState(
    existingSplits.find(s => s.memo?.toLowerCase().includes('principal'))?.amount_cents || 0
  );

  const diff = totalCents - (interestCents + principalCents);
  const isValid = diff === 0;

  return (
    <TableRow className="bg-muted/30 border-y-0">
      <TableCell></TableCell>
      <TableCell></TableCell>
      <TableCell colSpan={4} className="pl-8 py-4">
        <div className="flex flex-wrap items-end gap-4">
          <div className="space-y-1">
            <label className="text-[10px] uppercase font-bold text-muted-foreground">Interest Amount</label>
            <div className="relative">
              <span className="absolute left-2 top-2 text-xs text-muted-foreground">R</span>
              <Input 
                type="number" 
                className="h-8 w-32 pl-6 bg-background" 
                value={(interestCents / 100).toFixed(2)}
                onChange={(e) => setInterestCents(Math.round(parseFloat(e.target.value || '0') * 100))}
              />
            </div>
          </div>
          
          <div className="space-y-1">
            <label className="text-[10px] uppercase font-bold text-muted-foreground">Principal Amount</label>
            <div className="relative">
              <span className="absolute left-2 top-2 text-xs text-muted-foreground">R</span>
              <Input 
                type="number" 
                className="h-8 w-32 pl-6 bg-background" 
                value={(principalCents / 100).toFixed(2)}
                onChange={(e) => setPrincipalCents(Math.round(parseFloat(e.target.value || '0') * 100))}
              />
            </div>
          </div>

          <div className="flex gap-2">
            <Button 
              size="sm" 
              className="h-8" 
              disabled={!isValid || isLoading}
              onClick={() => onSave([
                { category_id: interestCat, amount_cents: interestCents, memo: 'Interest' },
                { category_id: principalCat, amount_cents: principalCents, memo: 'Principal' }
              ])}
            >
              {isLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4 mr-2" />}
              Save
            </Button>
            <Button variant="ghost" size="sm" className="h-8" onClick={onCancel}>
              <X className="h-4 w-4 mr-2" />
              Cancel
            </Button>
          </div>
        </div>
        
        {!isValid && (
          <p className="text-[10px] text-destructive font-bold mt-2">
            Difference: {formatZAR(diff)} (Must be zero)
          </p>
        )}
      </TableCell>
    </TableRow>
  );
}

function AddCategoryButton({ onCreated }: { onCreated: () => void }) {
  const [open, setOpen] = useState(false);
  const [name, setName] = useState('');
  
  const createMutation = useMutation({
    mutationFn: (name: string) => createCategory({ name }),
    onSuccess: () => {
      onCreated();
      setOpen(false);
      setName('');
    }
  });

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button variant="outline" size="sm" className="gap-2 bg-background">
          <Plus className="h-4 w-4" />
          <span>New Category</span>
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-80">
        <div className="grid gap-4">
          <div className="space-y-2">
            <h4 className="font-medium leading-none">New Category</h4>
            <p className="text-sm text-muted-foreground">
              Create a new category for your transactions.
            </p>
          </div>
          <div className="flex gap-2">
            <Input
              placeholder="e.g. Entertainment"
              value={name}
              onChange={(e) => setName(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && name && createMutation.mutate(name)}
            />
            <Button 
              size="sm" 
              disabled={!name || createMutation.isPending}
              onClick={() => createMutation.mutate(name)}
            >
              {createMutation.isPending ? <Loader2 className="h-4 w-4 animate-spin" /> : "Add"}
            </Button>
          </div>
        </div>
      </PopoverContent>
    </Popover>
  );
}
