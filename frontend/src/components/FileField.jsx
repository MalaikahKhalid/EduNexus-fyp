import React from 'react';

// Returns an error message, or '' if the file is fine
export const checkImage = (file) => {
  if (!file) return 'Please select an image.';
  if (!/\.(jpe?g|png)$/i.test(file.name)) return 'Only JPG or PNG images are allowed.';
  if (file.size > 5 * 1024 * 1024) return 'File must be under 5 MB.';
  return '';
};

const FileField = ({ label, hint, file, onChange, error }) => (
  <div>
    <label className="block text-xs font-medium text-[#2D4354] dark:text-[#FED7A5] mb-1">
      {label}
    </label>
    <input
      type="file"
      accept=".jpg,.jpeg,.png"
      onChange={(e) => onChange(e.target.files[0] || null)}
      className={`w-full px-3.5 py-2.5 min-h-[44px] rounded-xl border text-sm bg-white dark:bg-[#20212B] text-[#20212B] dark:text-[#FED7A5] focus:outline-hidden ${
        error ? 'border-[#9E6752]' : 'border-[#73766A]/30 dark:border-[#534145]'
      }`}
    />
    {hint && <p className="text-[11px] text-[#73766A] mt-1">{hint}</p>}
    {file && <p className="text-[11px] text-green-600 mt-1">Selected: {file.name}</p>}
    {error && <p className="text-[11px] text-[#9E6752] font-medium mt-1">{error}</p>}
  </div>
);

export default FileField;