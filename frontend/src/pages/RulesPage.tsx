import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { 
  listCategoryRules, 
  createCategoryRule, 
  deleteCategoryRule 
} from '@/api/category_rules';
import { getCategories } from '@/api/categories';
import { CategoryPicker } from '@/components/CategoryPicker';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { 
  ListFilter, 
  Loader2, 
  Trash2, 
  Plus 
} from 'lucide-react';
import { toast } from 'sonner';
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";

export default function RulesPage() {
  const queryClient = useQueryClient();
  const [pattern, setPattern] = useState('');
  const [categoryId, setCategoryId] = useState('');
  const [priority, setPriority] = useState(10);

  // Queries
  const { data: rules, isLoading: isRulesLoading } = useQuery({
    queryKey: ['category-rules'],
    queryFn: listCategoryRules,
  });

  const { data: categories, isLoading: isCategoriesLoading } = useQuery({
    queryKey: ['categories'],
    queryFn: getCategories,
  });

  // Mutations
  const createMutation = useMutation({
    mutationFn: () => createCategoryRule({ 
      pattern, 
      category_id: categoryId, 
      priority 
    }),
    onSuccess: (response) => {
      queryClient.invalidateQueries({ queryKey: ['category-rules'] });
      queryClient.invalidateQueries({ queryKey: ['transactions'] });
      
      if (response.categorized_count > 0) {
        toast.success(`${response.categorized_count} transaction(s) categorised`);
      } else {
        toast.success('Rule saved. No uncategorised transactions matched.');
      }
      
      // Reset form
      setPattern('');
      setCategoryId('');
      setPriority(10);
    },
    onError: () => {
      toast.error('Could not save rule. Check your connection and try again.');
    }
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteCategoryRule(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['category-rules'] });
      toast.success('Rule deleted');
    },
    onError: () => {
      toast.error('Could not delete rule. Check your connection and try again.');
    }
  });

  const handleAddRule = (e: React.FormEvent) => {
    e.preventDefault();
    if (pattern && categoryId) {
      createMutation.mutate();
    }
  };

  return (
    <div className="container mx-auto py-10 space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Categorisation Rules</h1>
          <p className="text-muted-foreground">
            Rules run automatically on import. New rules also apply to uncategorised transactions immediately.
          </p>
        </div>
      </div>

      {/* Inline Creation Form */}
      <Card className="bg-muted/50 border-none shadow-none">
        <CardContent className="pt-6">
          <form onSubmit={handleAddRule} className="grid grid-cols-1 md:grid-cols-[1fr_200px_80px_auto] gap-4 items-end">
            <div className="space-y-2">
              <label className="text-sm font-medium">Description Pattern</label>
              <Input
                placeholder="e.g. NETFLIX"
                className="bg-background"
                value={pattern}
                onChange={(e) => setPattern(e.target.value)}
              />
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Category</label>
              <CategoryPicker 
                value={categoryId}
                categories={Array.isArray(categories) ? categories : []}
                onChange={setCategoryId}
                isLoading={isCategoriesLoading}
              />
            </div>

            <div className="space-y-2">
              <label className="text-sm font-medium">Priority</label>
              <Input
                type="number"
                min="1"
                className="bg-background"
                value={priority}
                onChange={(e) => setPriority(parseInt(e.target.value) || 0)}
              />
            </div>

            <Button 
              type="submit" 
              className="gap-2"
              disabled={!pattern || !categoryId || createMutation.isPending}
            >
              {createMutation.isPending ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Plus className="h-4 w-4" />
              )}
              Add Rule
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Rules List */}
      <Card>
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Pattern</TableHead>
                <TableHead>Category</TableHead>
                <TableHead className="text-right">Priority</TableHead>
                <TableHead className="w-[100px] text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isRulesLoading ? (
                <TableRow>
                  <TableCell colSpan={4} className="h-24 text-center">
                    <div className="flex items-center justify-center gap-2">
                      <Loader2 className="h-4 w-4 animate-spin" />
                      <span>Loading rules...</span>
                    </div>
                  </TableCell>
                </TableRow>
              ) : rules?.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={4} className="h-64 text-center">
                    <div className="flex flex-col items-center justify-center gap-2 text-muted-foreground">
                      <ListFilter className="h-8 w-8 opacity-20" />
                      <div className="font-semibold">No rules yet</div>
                      <p className="text-sm">
                        Create your first rule to start auto-categorising transactions.
                      </p>
                    </div>
                  </TableCell>
                </TableRow>
              ) : (
                rules?.map((rule) => {
                  const category = categories?.find(c => c.id === rule.category_id);
                  return (
                    <TableRow key={rule.id}>
                      <TableCell className="font-mono text-sm">{rule.pattern}</TableCell>
                      <TableCell>{category?.name || 'Unknown Category'}</TableCell>
                      <TableCell className="text-right text-muted-foreground">{rule.priority}</TableCell>
                      <TableCell className="text-right">
                        <AlertDialog>
                          <AlertDialogTrigger asChild>
                            <Button variant="ghost" size="icon" className="text-destructive hover:text-destructive hover:bg-destructive/10">
                              <Trash2 className="h-4 w-4" />
                            </Button>
                          </AlertDialogTrigger>
                          <AlertDialogContent>
                            <AlertDialogHeader>
                              <AlertDialogTitle>Delete rule?</AlertDialogTitle>
                              <AlertDialogDescription>
                                This rule will no longer apply on future imports. Existing categorisations are not changed.
                              </AlertDialogDescription>
                            </AlertDialogHeader>
                            <AlertDialogFooter>
                              <AlertDialogCancel>Cancel</AlertDialogCancel>
                              <AlertDialogAction 
                                onClick={() => deleteMutation.mutate(rule.id)}
                                className="bg-destructive text-destructive-foreground hover:bg-destructive/90"
                              >
                                Delete
                              </AlertDialogAction>
                            </AlertDialogFooter>
                          </AlertDialogContent>
                        </AlertDialog>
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
