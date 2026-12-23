import { useEffect, useRef, useState } from 'react'
import { guidelinesApi } from '../../api/guidelinesApi'
import type { GuidelineDocument } from '../../lib/types'
import Combobox from './Combobox.tsx'

interface DocumentSearchSelectProps {
  selectedDocId: number | null
  onSelect: (doc: GuidelineDocument) => void
  onClear: () => void
  invalid?: boolean
}

export default function DocumentSearchSelect({
  selectedDocId,
  onSelect,
  onClear,
  invalid = false,
}: DocumentSearchSelectProps) {
  const [search, setSearch] = useState('')
  const [documents, setDocuments] = useState<GuidelineDocument[]>([])
  const [selectedDocument, setSelectedDocument] = useState<GuidelineDocument | null>(null)
  const [loading, setLoading] = useState(false)
  const timerRef = useRef<number | null>(null)

  useEffect(() => {
    const fetchDocuments = async () => {
      setLoading(true)
      try {
        const res = await guidelinesApi.searchDocuments({ q: search, limit: 50 })
        setDocuments(res.data)
      } catch {
        setDocuments([])
      } finally {
        setLoading(false)
      }
    }

    if (timerRef.current) window.clearTimeout(timerRef.current)
    timerRef.current = window.setTimeout(fetchDocuments, 300)

    return () => {
      if (timerRef.current) window.clearTimeout(timerRef.current)
    }
  }, [search])

  useEffect(() => {
    if (!selectedDocId || selectedDocument?.doc_id === selectedDocId) return
    let active = true
    guidelinesApi
      .getDocument(selectedDocId)
      .then((res) => {
        if (active) setSelectedDocument(res.data)
      })
      .catch(() => undefined)
    return () => {
      active = false
    }
  }, [selectedDocId, selectedDocument])

  const handleSelect = (item: { id: number }) => {
    const doc = documents.find((d) => d.doc_id === item.id)
    if (!doc) return
    setSelectedDocument(doc)
    onSelect(doc)
  }

  const handleClear = () => {
    setSearch('')
    onClear()
  }

  const toItem = (doc: GuidelineDocument) => ({
    id: doc.doc_id,
    label: doc.title,
    subLabel: [doc.publisher, doc.version_label].filter(Boolean).join(' · '),
  })

  return (
    <Combobox
      value={selectedDocId}
      items={documents.map(toItem)}
      selectedItem={selectedDocument?.doc_id === selectedDocId ? toItem(selectedDocument) : undefined}
      searchValue={search}
      onSearchChange={setSearch}
      onSelect={handleSelect}
      onClear={handleClear}
      placeholder="Chọn tài liệu"
      searchPlaceholder="Tìm tài liệu guideline..."
      loading={loading}
      emptyText="Không tìm thấy tài liệu phù hợp"
      invalid={invalid}
    />
  )
}
