"use client";

import React, { useState } from "react";
import { Search, X, Lightbulb } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

interface SemanticSearchBarProps {
  onSearch: (query: string) => void;
  placeholder?: string;
  exampleQueries?: string[];
  isLoading?: boolean;
}

export default function SemanticSearchBar({
  onSearch,
  placeholder = "Search using natural language...",
  exampleQueries = [
    "Students with machine learning experience",
    "React developers who have built e-commerce projects",
    "Final year CSE students with high CRS",
  ],
  isLoading = false,
}: SemanticSearchBarProps) {
  const [query, setQuery] = useState("");
  const [showExamples, setShowExamples] = useState(true);

  const handleSearch = () => {
    if (query.trim()) {
      onSearch(query.trim());
      setShowExamples(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      handleSearch();
    }
  };

  const handleExampleClick = (example: string) => {
    setQuery(example);
    onSearch(example);
    setShowExamples(false);
  };

  const handleClear = () => {
    setQuery("");
    setShowExamples(true);
  };

  return (
    <div className="space-y-4">
      {/* Search Input */}
      <div className="flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
          <Input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={placeholder}
            className="pl-10 pr-10 h-12 text-base"
            disabled={isLoading}
          />
          {query && !isLoading && (
            <button
              onClick={handleClear}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
            >
              <X className="h-5 w-5" />
            </button>
          )}
        </div>
        <Button
          onClick={handleSearch}
          disabled={!query.trim() || isLoading}
          size="lg"
          className="px-8"
        >
          {isLoading ? (
            <>
              <span className="mr-2">Searching...</span>
              <span className="animate-spin">⏳</span>
            </>
          ) : (
            "Search"
          )}
        </Button>
      </div>

      {/* Example Queries */}
      {showExamples && exampleQueries.length > 0 && (
        <Card className="bg-muted/50">
          <CardHeader className="pb-3">
            <CardTitle className="text-sm flex items-center gap-2">
              <Lightbulb className="h-4 w-4" />
              Try These Examples
            </CardTitle>
            <CardDescription className="text-xs">
              Click on an example to search instantly
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            <div className="flex flex-wrap gap-2">
              {exampleQueries.map((example, index) => (
                <Badge
                  key={index}
                  variant="secondary"
                  className="cursor-pointer hover:bg-secondary/80 transition-colors px-3 py-1.5"
                  onClick={() => handleExampleClick(example)}
                >
                  {example}
                </Badge>
              ))}
            </div>
            <button
              onClick={() => setShowExamples(false)}
              className="text-xs text-muted-foreground hover:text-foreground transition-colors"
            >
              Hide examples
            </button>
          </CardContent>
        </Card>
      )}

      {/* Search Tips */}
      {!showExamples && query && (
        <div className="text-sm text-muted-foreground space-y-1">
          <p className="flex items-start gap-2">
            <span className="font-semibold">💡 Tip:</span>
            <span>
              Be specific about skills, experience, and project types for better results
            </span>
          </p>
        </div>
      )}
    </div>
  );
}

