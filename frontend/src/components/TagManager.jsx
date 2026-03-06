import React, { useState, useEffect } from 'react';
import { getTags, searchTags, suggestTags } from '../api/client';

/**
 * 标签管理器组件
 * 功能：
 * - 显示所有标签
 * - 按标签筛选
 * - 标签搜索建议
 */
export default function TagManager({ onTagSelect, onTagSearch }) {
  const [tags, setTags] = useState(null);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [selectedTags, setSelectedTags] = useState([]);
  const [matchAll, setMatchAll] = useState(false);

  // 加载标签
  useEffect(() => {
    loadTags();
  }, []);

  // 标签搜索建议
  useEffect(() => {
    const timer = setTimeout(() => {
      if (searchQuery.trim()) {
        loadSuggestions(searchQuery);
      } else {
        setSuggestions([]);
      }
    }, 300);

    return () => clearTimeout(timer);
  }, [searchQuery]);

  async function loadTags() {
    setLoading(true);
    try {
      const data = await getTags();
      setTags(data);
    } catch (error) {
      console.error('加载标签失败:', error);
    } finally {
      setLoading(false);
    }
  }

  async function loadSuggestions(query) {
    try {
      const data = await suggestTags(query);
      setSuggestions(data.suggestions || []);
    } catch (error) {
      console.error('获取建议失败:', error);
    }
  }

  function handleAddSuggestion(tag) {
    if (!selectedTags.includes(tag)) {
      setSelectedTags([...selectedTags, tag]);
    }
    setSearchQuery('');
    setSuggestions([]);
  }

  function handleRemoveTag(tagToRemove) {
    setSelectedTags(selectedTags.filter(tag => tag !== tagToRemove));
  }

  async function handleSearch() {
    if (selectedTags.length === 0) return;

    setLoading(true);
    try {
      const results = await searchTags(selectedTags, matchAll);
      if (onTagSearch) {
        onTagSearch(results);
      }
    } catch (error) {
      console.error('标签搜索失败:', error);
    } finally {
      setLoading(false);
    }
  }

  function handleTagClick(category, tag) {
    const fullTag = `${category}:${tag}`;
    if (onTagSelect) {
      onTagSelect(fullTag);
    }
  }

  if (!tags) {
    return <div className="text-gray-500">加载中...</div>;
  }

  return (
    <div className="bg-white rounded-lg shadow p-4 mb-4">
      <h3 className="text-lg font-semibold mb-3">📑 标签管理</h3>

      {/* 标签选择区 */}
      <div className="mb-4">
        <div className="flex gap-2 mb-2">
          <input
            type="text"
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="搜索标签..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          <button
            onClick={handleSearch}
            disabled={selectedTags.length === 0 || loading}
            className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400"
          >
            {loading ? '搜索中...' : '搜索'}
          </button>
        </div>

        {/* 搜索建议 */}
        {suggestions.length > 0 && (
          <div className="mb-2 flex flex-wrap gap-2">
            {suggestions.map((tag, idx) => (
              <button
                key={idx}
                onClick={() => handleAddSuggestion(tag)}
                className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-sm hover:bg-gray-200"
              >
                + {tag}
              </button>
            ))}
          </div>
        )}

        {/* 已选标签 */}
        {selectedTags.length > 0 && (
          <div className="mb-3 flex flex-wrap gap-2">
            {selectedTags.map((tag, idx) => (
              <span
                key={idx}
                className="px-2 py-1 bg-blue-100 text-blue-800 rounded text-sm flex items-center gap-1"
              >
                {tag}
                <button
                  onClick={() => handleRemoveTag(tag)}
                  className="text-blue-600 hover:text-blue-800 font-bold"
                >
                  ×
                </button>
              </span>
            ))}
          </div>
        )}

        {/* 匹配模式 */}
        <label className="flex items-center gap-2 text-sm text-gray-600">
          <input
            type="checkbox"
            checked={matchAll}
            onChange={(e) => setMatchAll(e.target.checked)}
            className="rounded"
          />
          匹配所有标签 (AND)
        </label>
      </div>

      {/* 标签分类展示 */}
      <div className="space-y-3 max-h-96 overflow-y-auto">
        {Object.entries(tags.categories || {}).map(([category, tagList]) => (
          <div key={category}>
            <h4 className="font-medium text-gray-700 mb-2 capitalize">
              {category === 'case_type' && '📋 案件类型'}
              {category === 'topic' && '🏷️ 主题'}
              {category === 'year' && '📅 年份'}
              {category === 'institution' && '🏛️ 机构'}
              {category === 'party_type' && '👥 当事人'}
              {category === 'case_number' && '📁 案件编号'}
            </h4>
            <div className="flex flex-wrap gap-2">
              {tagList.map((tag, idx) => {
                const fullTag = `${category}:${tag}`;
                const count = tags.tag_counts?.[fullTag] || 0;
                const isSelected = selectedTags.includes(fullTag);

                return (
                  <button
                    key={idx}
                    onClick={() => {
                      if (isSelected) {
                        handleRemoveTag(fullTag);
                      } else {
                        handleAddSuggestion(fullTag);
                      }
                    }}
                    className={`px-2 py-1 rounded text-sm ${
                      isSelected
                        ? 'bg-blue-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {tag} <span className="text-gray-500">({count})</span>
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </div>

      {/* 统计信息 */}
      <div className="mt-4 pt-4 border-t text-sm text-gray-600">
        <div>总标签数：{tags.total_tags || 0}</div>
        <div>总文件数：{tags.total_files || 0}</div>
      </div>
    </div>
  );
}
