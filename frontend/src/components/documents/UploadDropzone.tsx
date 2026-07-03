"use client";

import React, { useCallback, useState } from "react";
import { Upload, File, X } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/Button";

interface UploadDropzoneProps {
  onUpload: (file: File) => void;
  isUploading: boolean;
}

const ALLOWED_TYPES = [
  "application/pdf",
  "image/png",
  "image/jpeg",
  "image/jpg",
  "text/plain",
  "text/csv",
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
];

const MAX_SIZE = 10 * 1024 * 1024; // 10MB

export function UploadDropzone({ onUpload, isUploading }: UploadDropzoneProps) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);

  const validateFile = (file: File): string | null => {
    if (!ALLOWED_TYPES.includes(file.type) && !file.name.match(/\.(pdf|png|jpg|jpeg|txt|csv|xlsx|docx)$/i)) {
      return "File type not supported. Please upload PDF, PNG, JPG, TXT, CSV, XLSX, or DOCX.";
    }
    if (file.size > MAX_SIZE) {
      return "File is too large. Maximum size is 10MB.";
    }
    return null;
  };

  const handleFile = (file: File) => {
    const validationError = validateFile(file);
    if (validationError) {
      setError(validationError);
      setSelectedFile(null);
      return;
    }
    setError(null);
    setSelectedFile(file);
  };

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragActive(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }, []);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  const handleUpload = () => {
    if (selectedFile) {
      onUpload(selectedFile);
    }
  };

  return (
    <div className="space-y-4">
      <div
        onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
        onDragLeave={() => setDragActive(false)}
        onDrop={handleDrop}
        className={cn(
          "flex flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 transition-colors",
          dragActive
            ? "border-indigo-500 bg-indigo-50 dark:bg-indigo-950"
            : "border-border hover:border-muted-foreground/50",
          error && "border-red-500"
        )}
      >
        <Upload className="mb-4 h-10 w-10 text-muted-foreground" />
        <p className="text-sm font-medium">
          Drag and drop your file here, or click to browse
        </p>
        <p className="mt-1 text-xs text-muted-foreground">
          PDF, PNG, JPG, TXT, CSV, XLSX, DOCX up to 10MB
        </p>
        <input
          type="file"
          className="hidden"
          id="file-upload"
          onChange={handleChange}
          accept=".pdf,.png,.jpg,.jpeg,.txt,.csv,.xlsx,.docx"
        />
        <label
          htmlFor="file-upload"
          className="mt-4 cursor-pointer rounded-lg border border-border bg-background px-4 py-2 text-sm font-medium hover:bg-accent"
        >
          Browse files
        </label>
      </div>

      {error && (
        <div className="flex items-center gap-2 rounded-lg bg-red-50 p-3 text-sm text-red-600 dark:bg-red-950 dark:text-red-400">
          <X className="h-4 w-4" />
          {error}
        </div>
      )}

      {selectedFile && !error && (
        <div className="flex items-center justify-between rounded-lg border border-border p-3">
          <div className="flex items-center gap-3">
            <File className="h-8 w-8 text-indigo-500" />
            <div>
              <p className="text-sm font-medium">{selectedFile.name}</p>
              <p className="text-xs text-muted-foreground">
                {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
          </div>
          <div className="flex gap-2">
            <Button
              size="sm"
              variant="ghost"
              onClick={() => setSelectedFile(null)}
            >
              Remove
            </Button>
            <Button size="sm" onClick={handleUpload} isLoading={isUploading}>
              Upload
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
