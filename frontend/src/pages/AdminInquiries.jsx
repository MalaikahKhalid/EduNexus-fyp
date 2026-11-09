import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { listInquiries, updateInquiry, deleteInquiry } from '../api/inquiries';
import Loader from '../components/Loader';
import { ArrowLeft, Mail, Check, RotateCcw, Trash2 } from 'lucide-react';

const AdminInquiries = () => {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('New');

  const load = async () => {
    try {
      setLoading(true);
      setError('');
      setItems((await listInquiries()) || []);
    } catch (err) {
      console.error(err);
      setError('Unable to load inquiries.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const toggleResolved = async (item) => {
    try {
      const updated = await updateInquiry(item.id, { is_resolved: !item.is_resolved });
      setItems((prev) => prev.map((i) => (i.id === item.id ? updated : i)));
    } catch (err) {
      alert('Could not update inquiry.');
    }
  };

  const remove = async (id) => {
    if (!window.confirm('Delete this inquiry?')) return;
    try {
      await deleteInquiry(id);
      setItems((prev) => prev.filter((i) => i.id !== id));
    } catch (err) {
      alert('Could not delete inquiry.');
    }
  };

  const shown = items.filter((i) =>
    filter === 'All' ? true : filter === 'New' ? !i.is_resolved : i.is_resolved
  );

  if (loading) return <Loader message="Loading inquiries..." />;

  return (
    <div className="max-w-4xl mx-auto py-8 space-y-6">
      <Link
        to="/admin"
        className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#73766A] hover:text-[#2D4354] dark:hover:text-[#FED7A5] min-h-[44px]"
      >
        <ArrowLeft className="w-4 h-4" />
        <span>Back to Admin Dashboard</span>
      </Link>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-bold text-[#20212B] dark:text-[#f3f4f6]">
          Inquiries ({shown.length})
        </h1>
        <div className="flex gap-1.5">
          {['New', 'Resolved', 'All'].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3.5 py-2 rounded-xl text-xs font-semibold cursor-pointer ${
                filter === f
                  ? 'bg-[#2D4354] text-white dark:bg-[#FED7A5] dark:text-[#20212B]'
                  : 'bg-[#fcfbf9] dark:bg-[#1a1b23] text-[#73766A] dark:text-slate-300'
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {error && <div className="p-3 rounded-xl bg-[#9E6752]/10 text-[#9E6752] text-xs">{error}</div>}

      {shown.length === 0 ? (
        <div className="p-10 rounded-2xl bg-white dark:bg-[#20212B] border border-[#73766A]/20 text-center text-xs text-[#73766A]">
          No inquiries here.
        </div>
      ) : (
        <div className="space-y-4">
          {shown.map((i) => (
            <div
              key={i.id}
              className="p-5 rounded-2xl bg-white dark:bg-[#20212B] border border-[#73766A]/20 dark:border-[#73766A]/30 space-y-3 text-xs"
            >
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <p className="text-sm font-bold text-[#20212B] dark:text-[#f3f4f6]">{i.subject}</p>
                  <p className="text-[#73766A] dark:text-slate-400">
                    {i.name} &middot; {i.email} &middot; {new Date(i.created_at).toLocaleString()}
                  </p>
                </div>
                <span
                  className={`px-2.5 py-1 rounded-full text-[11px] font-semibold border ${
                    i.is_resolved
                      ? 'bg-[#73766A]/20 border-[#73766A] text-[#2D4354] dark:text-[#FED7A5]'
                      : 'bg-[#FED7A5]/50 border-[#9E6752] text-[#534145]'
                  }`}
                >
                  {i.is_resolved ? 'Resolved' : 'New'}
                </span>
              </div>

              <p className="whitespace-pre-wrap text-[#20212B] dark:text-[#f3f4f6]">{i.message}</p>

              <div className="flex flex-wrap items-center gap-2 pt-1">
                <a
                  href={`mailto:${i.email}?subject=${encodeURIComponent('Re: ' + i.subject)}`}
                  className="inline-flex items-center gap-1 px-3 py-2 rounded-xl bg-[#2D4354]/10 text-[#2D4354] dark:text-[#FED7A5] font-semibold"
                >
                  <Mail className="w-3.5 h-3.5" />
                  <span>Reply by email</span>
                </a>
                <button
                  onClick={() => toggleResolved(i)}
                  className="inline-flex items-center gap-1 px-3 py-2 rounded-xl bg-[#73766A]/15 text-[#2D4354] dark:text-[#FED7A5] font-semibold cursor-pointer"
                >
                  {i.is_resolved ? <RotateCcw className="w-3.5 h-3.5" /> : <Check className="w-3.5 h-3.5" />}
                  <span>{i.is_resolved ? 'Reopen' : 'Mark resolved'}</span>
                </button>
                <button
                  onClick={() => remove(i.id)}
                  className="inline-flex items-center gap-1 px-3 py-2 rounded-xl bg-[#9E6752]/15 text-[#9E6752] font-semibold cursor-pointer"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                  <span>Delete</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AdminInquiries;