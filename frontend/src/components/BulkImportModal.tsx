import { useState, useEffect, useRef } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { discoverPdf, uploadStatement, type DiscoveryResult, type ImportResult } from '@/api/imports';
import { listAccounts, updateAccount, type AccountRead } from '@/api/accounts';
import { Loader2, CheckCircle2, XCircle, Link as LinkIcon, FileText, Upload } from 'lucide-react';
import { toast } from 'sonner';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { cn } from '@/lib/utils';

interface BulkImportModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

type FileStatus = 'pending' | 'discovering' | 'needs_link' | 'importing' | 'completed' | 'error';

interface QueueItem {
  file: File;
  status: FileStatus;
  discovery?: DiscoveryResult;
  error?: string;
  result?: ImportResult;
}

export function BulkImportModal({ open, onOpenChange }: BulkImportModalProps) {
  const queryClient = useQueryClient();
  const [queue, setQueue] = useState<QueueItem[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [accounts, setAccounts] = useState<AccountRead[]>([]);
  const [linkingIdx, setLinkingIdx] = useState<number | null>(null);
  const [selectedAccountId, setSelectedAccountId] = useState<string>("");
  
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (open) {
      listAccounts().then(setAccounts).catch(err => {
        console.error("Failed to load accounts", err);
        toast.error("Failed to load accounts");
      });
    } else {
      setQueue([]);
      setIsProcessing(false);
      setLinkingIdx(null);
      setSelectedAccountId("");
    }
  }, [open]);

  const onFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const newFiles = Array.from(e.target.files).map(f => ({
        file: f,
        status: 'pending' as FileStatus
      }));
      setQueue(prev => [...prev, ...newFiles]);
    }
  };

  const processNext = async (startIndex: number = 0) => {
    setIsProcessing(true);
    const updatedQueue = [...queue];

    for (let i = startIndex; i < updatedQueue.length; i++) {
      const item = updatedQueue[i];
      if (item.status === 'completed' || item.status === 'error') continue;

      // Step 1: Discover
      updatedQueue[i] = { ...item, status: 'discovering' };
      setQueue([...updatedQueue]);

      try {
        const discovery = await discoverPdf(item.file);
        updatedQueue[i] = { ...updatedQueue[i], discovery };
        setQueue([...updatedQueue]);

        // Step 2: Match account
        const matchedAccount = accounts.find(a => a.account_identifier === discovery.account_identifier);

        if (matchedAccount) {
          // Step 3: Import
          updatedQueue[i] = { ...updatedQueue[i], status: 'importing' };
          setQueue([...updatedQueue]);
          
          const result = await uploadStatement(matchedAccount.id, item.file);
          updatedQueue[i] = { ...updatedQueue[i], status: 'completed', result };
          setQueue([...updatedQueue]);
        } else {
          // Needs link
          updatedQueue[i] = { ...updatedQueue[i], status: 'needs_link' };
          setQueue([...updatedQueue]);
          // Stop sequential processing until user links
          setIsProcessing(false);
          setLinkingIdx(i);
          return;
        }
      } catch (err: any) {
        console.error("Process error", err);
        updatedQueue[i] = { 
          ...updatedQueue[i], 
          status: 'error', 
          error: err.response?.data?.detail || err.message || "Unknown error" 
        };
        setQueue([...updatedQueue]);
        toast.error(`Error processing ${item.file.name}: ${updatedQueue[i].error}`);
      }
    }

    setIsProcessing(false);
    const completed = updatedQueue.filter(i => i.status === 'completed').length;
    const totalAdded = updatedQueue.reduce((acc, curr) => acc + (curr.result?.added || 0), 0);
    
    if (completed > 0) {
      toast.success(`Bulk import finished: ${completed} files processed, ${totalAdded} transactions added.`);
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
    }
  };

  const handleLink = async () => {
    if (linkingIdx === null || !selectedAccountId) return;

    const item = queue[linkingIdx];
    const identifier = item.discovery?.account_identifier;

    if (!identifier) {
       toast.error("Could not find account identifier in PDF.");
       return;
    }

    try {
      // 1. Update account with identifier
      await updateAccount(selectedAccountId, { account_identifier: identifier });
      
      // 2. Refresh local accounts list
      const updatedAccounts = await listAccounts();
      setAccounts(updatedAccounts);

      // 3. Resume processing from this item
      setLinkingIdx(null);
      setSelectedAccountId("");
      
      // We don't need to manually update this item's status, 
      // processNext will pick it up and see it now matches an account.
      processNext(linkingIdx);
    } catch (err) {
      toast.error("Failed to link account");
    }
  };

  const completedCount = queue.filter(i => i.status === 'completed' || i.status === 'error').length;
  const progress = queue.length > 0 ? (completedCount / queue.length) * 100 : 0;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-xl">
        <DialogHeader>
          <DialogTitle>Bulk Import Statements</DialogTitle>
          <DialogDescription>
            Upload multiple PDF statements. They will be processed and matched to your accounts automatically.
          </DialogDescription>
        </DialogHeader>

        <div className="flex flex-col gap-4 py-4">
          {queue.length === 0 ? (
            <div 
              onClick={() => fileInputRef.current?.click()}
              className="border-2 border-dashed border-muted rounded-lg p-12 flex flex-col items-center gap-2 cursor-pointer hover:bg-muted/50 transition-colors"
            >
              <Upload className="size-8 text-muted-foreground" />
              <p className="font-medium">Click to select files</p>
              <p className="text-sm text-muted-foreground text-center">
                Supports FNB, Nedbank, and TymeBank PDFs
              </p>
              <input 
                ref={fileInputRef}
                type="file" 
                multiple 
                accept="application/pdf" 
                className="hidden" 
                onChange={onFileChange} 
              />
            </div>
          ) : (
            <div className="flex flex-col gap-4">
              <div className="w-full bg-muted rounded-full h-2 overflow-hidden">
                <div 
                  className="bg-primary h-full transition-all duration-300" 
                  style={{ width: `${progress}%` }} 
                />
              </div>

              <div className="max-h-[300px] overflow-y-auto border rounded-md">
                {queue.map((item, i) => (
                  <div key={i} className="flex items-center gap-3 p-3 border-b last:border-0">
                    <FileText className="size-5 text-muted-foreground flex-shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">{item.file.name}</p>
                      <p className="text-xs text-muted-foreground capitalize">
                        {item.status.replace('_', ' ')}
                        {item.status === 'completed' && ` • ${item.result?.added} added`}
                      </p>
                    </div>
                    <div className="flex-shrink-0">
                      {item.status === 'pending' && <div className="size-4 rounded-full border-2" />}
                      {(item.status === 'discovering' || item.status === 'importing') && (
                        <Loader2 className="size-4 animate-spin text-primary" />
                      )}
                      {item.status === 'completed' && <CheckCircle2 className="size-4 text-green-500" />}
                      {item.status === 'error' && <XCircle className="size-4 text-destructive" />}
                      {item.status === 'needs_link' && <LinkIcon className="size-4 text-amber-500" />}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {linkingIdx !== null && (
            <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 flex flex-col gap-3">
              <div className="flex items-start gap-3">
                <LinkIcon className="size-5 text-amber-600 mt-0.5" />
                <div>
                  <p className="text-sm font-semibold text-amber-900">Link Statement to Account</p>
                  <p className="text-xs text-amber-700">
                    We found identifier <code className="bg-amber-100 px-1 rounded">{queue[linkingIdx].discovery?.account_identifier}</code> in <span className="font-medium">{queue[linkingIdx].file.name}</span>. 
                    Which account does this belong to?
                  </p>
                </div>
              </div>
              
              <Select value={selectedAccountId} onValueChange={setSelectedAccountId}>
                <SelectTrigger className="bg-white">
                  <SelectValue placeholder="Select account..." />
                </SelectTrigger>
                <SelectContent>
                  {accounts.map(a => (
                    <SelectItem key={a.id} value={a.id}>
                      {a.name} ({a.institution})
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>

              <Button 
                size="sm" 
                className="w-full" 
                onClick={handleLink}
                disabled={!selectedAccountId}
              >
                Link & Continue
              </Button>
            </div>
          )}
        </div>

        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>
            {queue.length > 0 && completedCount === queue.length ? "Close" : "Cancel"}
          </Button>
          {queue.length > 0 && !isProcessing && linkingIdx === null && completedCount < queue.length && (
            <Button onClick={() => processNext(0)}>
              Start Import
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
