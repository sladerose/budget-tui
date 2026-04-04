import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  getTransactions, 
  updateTransaction 
} from '@/api/transactions';
import { listAccounts } from '@/api/accounts';
import { getCategories, createCategory } from '@/api/categories';
import { formatZAR } from '@/lib/utils';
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
import { Search, Filter, Loader2, Check, ChevronsUpDown, Plus } from 'lucide-react';
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command"
import { buttonVariants, Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

export function TransactionsPage() {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState('');
  const [accountId, setAccountId] = useState<string>('all');
  const [categoryId, setCategoryId] = useState<string>('all');

  // Queries
  const { data: transactions, isLoading: isTransactionsLoading } = useQuery({
    queryKey: ['transactions', accountId, categoryId, search],
    queryFn: () => getTransactions({ 
      account_id: accountId === 'all' ? undefined : accountId,
      category_id: categoryId === 'all' ? undefined : categoryId,
      search: search || undefined
    }),
  });

  const { data: accounts } = useQuery({
    queryKey: ['accounts'],
    queryFn: listAccounts,
  });

  const { data: categories } = useQuery({
    queryKey: ['categories'],
    queryFn: getCategories,
  });

  // Mutation
  const updateCategoryMutation = useMutation({
    mutationFn: ({ id, categoryId }: { id: string, categoryId: string | null }) => 
      updateTransaction(id, { category_id: categoryId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transactions'] });
    },
  });

  const handleCategoryChange = (transactionId: string, newCategoryId: string) => {
    updateCategoryMutation.mutate({ 
      id: transactionId, 
      categoryId: newCategoryId === 'none' ? null : newCategoryId 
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
          <div className="grid gap-4 md:grid-cols-4">
            <div className="relative">
              <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search description..."
                className="pl-8 bg-background"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>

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
            
            <AddCategoryButton onCreated={() => queryClient.invalidateQueries({ queryKey: ['categories'] })} />
            
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <Filter className="h-4 w-4" />
              <span>{transactions?.length || 0} transactions found</span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* List */}
      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-[120px]">Date</TableHead>
                <TableHead>Description</TableHead>
                <TableHead>Account</TableHead>
                <TableHead>Category</TableHead>
                <TableHead className="text-right">Amount</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isTransactionsLoading ? (
                <TableRow>
                  <TableCell colSpan={5} className="h-24 text-center">
                    <div className="flex items-center justify-center gap-2">
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span>Loading transactions...</span>
                    </div>
                  </TableCell>
                </TableRow>
              ) : transactions?.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={5} className="h-24 text-center text-muted-foreground">
                    No transactions found. Try adjusting your filters.
                  </TableCell>
                </TableRow>
              ) : (
                transactions?.map((transaction) => {
                  const account = Array.isArray(accounts) ? accounts.find(a => a.id === transaction.account_id) : null;

                  return (
                    <TableRow key={transaction.id} className="group">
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
                          categories={Array.isArray(categories) ? categories : []}
                          onChange={(val) => handleCategoryChange(transaction.id, val)}
                          isLoading={updateCategoryMutation.isPending && updateCategoryMutation.variables?.id === transaction.id}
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
                  );
                })
              )}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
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
      <PopoverTrigger
        className={cn(
          buttonVariants({ variant: 'outline' }),
          "gap-2 bg-background"
        )}
      >
        <Plus className="h-4 w-4" />
        <span>New Category</span>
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

interface CategoryPickerProps {
  value: string;
  categories: { id: string; name: string }[];
  onChange: (value: string) => void;
  isLoading?: boolean;
}

function CategoryPicker({ value, categories, onChange, isLoading }: CategoryPickerProps) {
  const [open, setOpen] = useState(false)
  const currentCategory = categories.find(c => c.id === value);

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger
        disabled={isLoading}
        className={cn(
          buttonVariants({ variant: 'ghost' }),
          "h-8 w-[180px] justify-between px-2 font-normal hover:bg-muted"
        )}
      >
        <div className="flex items-center gap-2 truncate">
          {isLoading ? (
            <Loader2 className="h-3 w-3 animate-spin" />
          ) : null}
          <span className={cn("truncate", !currentCategory && "text-muted-foreground italic")}>
            {currentCategory ? currentCategory.name : "Uncategorised"}
          </span>
        </div>
        <ChevronsUpDown className="ml-2 h-3 w-3 shrink-0 opacity-50" />
      </PopoverTrigger>
      <PopoverContent className="w-[200px] p-0">
        <Command>
          <CommandInput placeholder="Search category..." />
          <CommandList>
            <CommandEmpty>No category found.</CommandEmpty>
            <CommandGroup>
              <CommandItem
                value="none"
                onSelect={() => {
                  onChange("none")
                  setOpen(false)
                }}
              >
                <Check
                  className={cn(
                    "mr-2 h-4 w-4",
                    !value ? "opacity-100" : "opacity-0"
                  )}
                />
                Uncategorised
              </CommandItem>
              {categories.map((category) => (
                <CommandItem
                  key={category.id}
                  value={category.name}
                  onSelect={() => {
                    onChange(category.id)
                    setOpen(false)
                  }}
                >
                  <Check
                    className={cn(
                      "mr-2 h-4 w-4",
                      value === category.id ? "opacity-100" : "opacity-0"
                    )}
                  />
                  {category.name}
                </CommandItem>
              ))}
            </CommandGroup>
          </CommandList>
        </Command>
      </PopoverContent>
    </Popover>
  )
}
