import { useState, useRef } from 'react';
import { useMutation } from '@tanstack/react-query';
import { AlertCircle, FileText, Loader2, Upload } from 'lucide-react';
import type { AxiosError } from 'axios';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import { uploadStatement } from '@/api/imports';
import type { ImportResult as ImportResultType } from '@/api/imports';
import type { AccountRead } from '@/api/accounts';
import { ImportResult } from './ImportResult';

interface ImportFormProps {
  account: AccountRead | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSuccess: () => void;
}

export function ImportForm({ account, open, onOpenChange, onSuccess }: ImportFormProps) {
  const [file, setFile] = useState<File | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [result, setResult] = useState<ImportResultType | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const mutation = useMutation({
    mutationFn: (variables: { accountId: string; file: File }) =>
      uploadStatement(variables.accountId, variables.file),
    onSuccess: (data) => {
      setResult(data);
      onSuccess();
    },
    onError: (error: AxiosError<{ detail: string }>) => {
      const status = error.response?.status;
      const detail = error.response?.data?.detail;

      if (status === 409) {
        setErrorMessage("This exact PDF has already been imported.");
      } else if (status === 422) {
        if (detail?.toLowerCase().includes("scanned")) {
          setErrorMessage("Cannot read this PDF. Upload a text-based PDF from your bank.");
        } else if (detail?.toLowerCase().includes("unsupported")) {
          setErrorMessage("Unsupported bank format. Only FNB is supported right now.");
        } else {
          setErrorMessage(detail || "Invalid statement file.");
        }
      } else {
        setErrorMessage("Upload failed. Check your connection and try again.");
      }
    },
  });

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0];
    if (selected && selected.type === 'application/pdf') {
      setFile(selected);
      setErrorMessage(null);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const selected = e.dataTransfer.files?.[0];
    if (selected && selected.type === 'application/pdf') {
      setFile(selected);
      setErrorMessage(null);
    }
  };

  const handleUpload = () => {
    if (account && file) {
      mutation.mutate({ accountId: account.id, file });
    }
  };

  const handleClose = () => {
    onOpenChange(false);
    // Reset state after dialog closes (slight delay for transition)
    setTimeout(() => {
      setFile(null);
      setResult(null);
      setErrorMessage(null);
      mutation.reset();
    }, 200);
  };

  if (!account) return null;

  return (
    <Dialog open={open} onOpenChange={(val: boolean) => { if (!val) handleClose(); }}>
      <DialogContent className="sm:max-w-[425px]">
        {!result ? (
          <>
            <DialogHeader>
              <DialogTitle>Upload Statement</DialogTitle>
              <div className="flex items-center gap-2 mt-2">
                <span className="text-xs text-muted-foreground uppercase tracking-wider">Account</span>
                <span className="text-sm font-medium">{account.name}</span>
              </div>
            </DialogHeader>

            <div className="space-y-4 py-4">
              <div
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
                className={cn(
                  "relative flex flex-col items-center justify-center p-8 rounded-xl border-2 border-dashed transition-colors cursor-pointer",
                  dragOver 
                    ? "border-emerald-500 bg-emerald-500/5" 
                    : "border-border bg-muted/30 hover:bg-muted/50"
                )}
              >
                <input
                  type="file"
                  accept=".pdf"
                  ref={fileInputRef}
                  onChange={handleFileChange}
                  className="hidden"
                />
                
                {file ? (
                  <div className="flex flex-col items-center text-center gap-2">
                    <FileText className="size-8 text-emerald-500" />
                    <span className="max-w-[200px] truncate text-sm font-medium">
                      {file.name}
                    </span>
                    <Button 
                      variant="ghost" 
                      size="sm" 
                      onClick={(e: React.MouseEvent) => { e.stopPropagation(); setFile(null); }}
                      className="text-xs h-7 text-muted-foreground hover:text-foreground"
                    >
                      Clear
                    </Button>
                  </div>
                ) : (
                  <div className="flex flex-col items-center text-center gap-2">
                    <Upload className="size-8 text-muted-foreground" />
                    <p className="text-sm">
                      Drop your PDF statement here, or <span className="text-emerald-500">click to browse</span>
                    </p>
                  </div>
                )}
              </div>

              {errorMessage && (
                <div className="flex gap-2 p-3 rounded-lg bg-destructive/10 text-destructive border border-destructive/20">
                  <AlertCircle className="size-4 shrink-0 mt-0.5" />
                  <div className="space-y-1">
                    <p className="text-sm font-medium">Cannot read this PDF</p>
                    <p className="text-xs leading-relaxed">{errorMessage}</p>
                  </div>
                </div>
              )}
            </div>

            <div className="flex flex-col gap-2">
              <Button
                onClick={handleUpload}
                disabled={!file || mutation.isPending}
                className="w-full"
              >
                {mutation.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Uploading...
                  </>
                ) : (
                  'Upload Statement'
                )}
              </Button>
              <Button 
                variant="ghost" 
                onClick={handleClose} 
                disabled={mutation.isPending}
                className="w-full"
              >
                Cancel
              </Button>
            </div>
          </>
        ) : (
          <>
            <DialogHeader>
              <DialogTitle>Import Successful</DialogTitle>
            </DialogHeader>
            <ImportResult result={result} onDone={handleClose} />
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}
