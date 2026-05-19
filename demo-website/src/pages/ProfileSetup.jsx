import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { CheckCircle, ChevronRight, ChevronLeft, Save } from 'lucide-react'
import { calcAge } from '../utils/matcher'
import './ProfileSetup.css'

const STEPS = ['Personal', 'Identity', 'Education & Work', 'Documents']

const STATES = ['Andhra Pradesh','Arunachal Pradesh','Assam','Bihar','Chhattisgarh','Goa','Gujarat','Haryana','Himachal Pradesh','Jharkhand','Karnataka','Kerala','Madhya Pradesh','Maharashtra','Manipur','Meghalaya','Mizoram','Nagaland','Odisha','Punjab','Rajasthan','Sikkim','Tamil Nadu','Telangana','Tripura','Uttar Pradesh','Uttarakhand','West Bengal','Andaman and Nicobar Islands','Chandigarh','Dadra and Nagar Haveli and Daman and Diu','Delhi','Jammu and Kashmir','Ladakh','Lakshadweep','Puducherry']

const DOCS = ['Aadhaar Card','Bank Passbook','Land Records / Khatauni','Caste Certificate','Income Certificate','Domicile Certificate','Birth Certificate','Disability Certificate','Ration Card','Voter ID','Driving Licence','Class 10 Marksheet','Class 12 Marksheet','Graduation Certificate']

function CheckboxGrid({ options, selected, onChange }) {
  const toggle = (val) => {
    if (selected.includes(val)) onChange(selected.filter(v => v !== val))
    else onChange([...selected, val])
  }
  return (
    <div className="checkbox-group">
      {options.map(opt => (
        <div
          key={opt}
          role="checkbox"
          aria-checked={selected.includes(opt)}
          tabIndex={0}
          className={`checkbox-item ${selected.includes(opt) ? 'checked' : ''}`}
          onClick={() => toggle(opt)}
          onKeyDown={(e) => (e.key === ' ' || e.key === 'Enter') && toggle(opt)}
        >
          {selected.includes(opt) && <span style={{ fontSize: 12 }}>✓</span>}
          {opt}
        </div>
      ))}
    </div>
  )
}

export default function ProfileSetup() {
  const navigate = useNavigate()
  const saved = JSON.parse(localStorage.getItem('userProfile') || '{}')

  const token = localStorage.getItem('access_token');
  
  const [step, setStep] = useState(0)
  const [form, setForm] = useState({
    name: '', phone: '', email: '', state: '', district: '',
    gender: '', date_of_birth: '', caste: '', annual_income: '',
    occupation: '', education: '', is_disabled: false, is_minority: false,
    minority_community: '', documents: [],
    ...saved,
  })

  // Fetch profile from backend if logged in
  useEffect(() => {
    if (token) {
      fetch('http://localhost:8000/profile', {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      .then(res => res.ok ? res.json() : null)
      .then(data => {
        if (data) setForm(prev => ({ ...prev, ...data }));
      })
      .catch(console.error);
    }
  }, [token]);

  const set = (key, val) => setForm(f => ({ ...f, [key]: val }))
  const e = (key) => (ev) => set(key, ev.target.value)

  const save = async () => {
    const age = calcAge(form.date_of_birth)
    const profile = { ...form, age, annual_income: parseInt(form.annual_income) || null }
    
    // Save locally for frontend usage
    localStorage.setItem('userProfile', JSON.stringify(profile))
    
    // Save to backend if logged in
    if (token) {
      try {
        await fetch('http://localhost:8000/profile', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify(profile)
        });
      } catch (err) {
        console.error("Failed to sync profile to server", err);
      }
    }
    
    navigate('/my-schemes')
  }

  const canProceed = [
    form.name && form.state && form.gender,
    form.caste && form.annual_income,
    form.education && form.occupation,
    true,
  ][step]

  return (
    <div className="page profile-page">
      <div className="profile-header">
        <h1 className="section-title">
          {saved.name ? 'Update Your Profile' : 'Build Your Profile'}
        </h1>
        <p className="section-sub">Your information is stored only on this device and never shared.</p>
      </div>

      {/* Step indicator */}
      <div className="steps">
        {STEPS.map((label, i) => (
          <div className="step-item" key={i}>
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4 }}>
              <div className={`step-circle ${i < step ? 'done' : i === step ? 'active' : ''}`}>
                {i < step ? <CheckCircle size={16} /> : i + 1}
              </div>
              <span className="step-label">{label}</span>
            </div>
            {i < STEPS.length - 1 && <div className={`step-line ${i < step ? 'done' : ''}`} />}
          </div>
        ))}
      </div>

      <div className="profile-card card fade-in">
        {/* Step 0: Personal */}
        {step === 0 && (
          <div className="step-content">
            <h3 className="step-title">Personal Information</h3>
            <div className="grid-2">
              <div className="form-group">
                <label>Full Name *</label>
                <input value={form.name} onChange={e('name')} placeholder="Your full name" />
              </div>
              <div className="form-group">
                <label>Mobile Number</label>
                <input value={form.phone} onChange={e('phone')} placeholder="+91 XXXXX XXXXX" />
              </div>
              <div className="form-group">
                <label>Email Address</label>
                <input value={form.email} onChange={e('email')} type="email" placeholder="you@example.com" />
              </div>
              <div className="form-group">
                <label>Date of Birth</label>
                <input value={form.date_of_birth} onChange={e('date_of_birth')} type="date" />
              </div>
              <div className="form-group">
                <label>Gender *</label>
                <select value={form.gender} onChange={e('gender')}>
                  <option value="">Select gender</option>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other / Transgender</option>
                </select>
              </div>
              <div className="form-group">
                <label>State / UT *</label>
                <select value={form.state} onChange={e('state')}>
                  <option value="">Select state</option>
                  {STATES.map(s => <option key={s} value={s}>{s}</option>)}
                </select>
              </div>
              <div className="form-group">
                <label>District</label>
                <input value={form.district} onChange={e('district')} placeholder="Your district" />
              </div>
            </div>
          </div>
        )}

        {/* Step 1: Identity */}
        {step === 1 && (
          <div className="step-content">
            <h3 className="step-title">Identity & Financial Details</h3>
            <div className="grid-2">
              <div className="form-group">
                <label>Caste Category *</label>
                <select value={form.caste} onChange={e('caste')}>
                  <option value="">Select category</option>
                  <option value="General">General</option>
                  <option value="OBC">OBC</option>
                  <option value="SC">SC</option>
                  <option value="ST">ST</option>
                  <option value="EWS">EWS</option>
                </select>
              </div>
              <div className="form-group">
                <label>Annual Family Income (₹) *</label>
                <input value={form.annual_income} onChange={e('annual_income')} type="number" placeholder="e.g. 250000" />
              </div>
              <div className="form-group" style={{ gridColumn: '1/-1' }}>
                <label>Are you a Minority?</label>
                <div style={{ display: 'flex', gap: 12, marginTop: 4 }}>
                  {['No', 'Yes'].map(opt => (
                    <label key={opt} className={`checkbox-item ${form.is_minority === (opt === 'Yes') ? 'checked' : ''}`}
                      onClick={() => set('is_minority', opt === 'Yes')} style={{ cursor: 'pointer' }}>
                      {opt}
                    </label>
                  ))}
                </div>
              </div>
              {form.is_minority && (
                <div className="form-group">
                  <label>Minority Community</label>
                  <select value={form.minority_community} onChange={e('minority_community')}>
                    <option value="">Select community</option>
                    {['Muslim', 'Christian', 'Sikh', 'Buddhist', 'Zoroastrian', 'Jain'].map(c => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
              )}
              <div className="form-group">
                <label>Person with Disability?</label>
                <div style={{ display: 'flex', gap: 12, marginTop: 4 }}>
                  {['No', 'Yes'].map(opt => (
                    <label key={opt} className={`checkbox-item ${form.is_disabled === (opt === 'Yes') ? 'checked' : ''}`}
                      onClick={() => set('is_disabled', opt === 'Yes')} style={{ cursor: 'pointer' }}>
                      {opt}
                    </label>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Step 2: Education & Work */}
        {step === 2 && (
          <div className="step-content">
            <h3 className="step-title">Education & Occupation</h3>
            <div className="grid-2">
              <div className="form-group">
                <label>Highest Education Level *</label>
                <select value={form.education} onChange={e('education')}>
                  <option value="">Select education</option>
                  <option value="below-10th">Below 10th</option>
                  <option value="10th">10th / Matric</option>
                  <option value="12th">12th / 2nd PUC / Intermediate</option>
                  <option value="graduate">Graduate (UG Degree)</option>
                  <option value="post-graduate">Post Graduate (PG Degree)</option>
                  <option value="diploma">Diploma / ITI</option>
                  <option value="phd">PhD / Doctorate</option>
                </select>
              </div>
              <div className="form-group">
                <label>Occupation *</label>
                <select value={form.occupation} onChange={e('occupation')}>
                  <option value="">Select occupation</option>
                  <option value="student">Student</option>
                  <option value="farmer">Farmer</option>
                  <option value="labourer">Daily Wage Labourer</option>
                  <option value="unemployed">Unemployed</option>
                  <option value="salaried">Salaried (Private)</option>
                  <option value="self-employed">Self Employed</option>
                  <option value="business">Business Owner</option>
                  <option value="homemaker">Homemaker</option>
                  <option value="retired">Retired</option>
                </select>
              </div>
              <div className="form-group" style={{ gridColumn: '1/-1' }}>
                <label>Current Course / Field (optional)</label>
                <input value={form.course || ''} onChange={e('course')} placeholder="e.g. B.Tech Computer Science, MBBS, BA History" />
              </div>
              <div className="form-group" style={{ gridColumn: '1/-1' }}>
                <label>Name of Institution (optional)</label>
                <input value={form.institution || ''} onChange={e('institution')} placeholder="e.g. Bangalore University, IIT Delhi" />
              </div>
            </div>
          </div>
        )}

        {/* Step 3: Documents */}
        {step === 3 && (
          <div className="step-content">
            <h3 className="step-title">Documents You Have</h3>
            <p style={{ fontSize: 13, color: 'var(--text2)', marginBottom: 20, lineHeight: 1.6 }}>
              Select all documents you currently have. This helps us show you which schemes you can immediately apply to
              vs which require you to get more documents first.
            </p>
            <CheckboxGrid
              options={DOCS}
              selected={form.documents}
              onChange={(val) => set('documents', val)}
            />
            <div className="step-tip card" style={{ marginTop: 24, padding: '14px 18px', display: 'flex', gap: 12, alignItems: 'flex-start' }}>
              <span style={{ fontSize: 20 }}>💡</span>
              <div>
                <div style={{ fontWeight: 600, fontSize: 13, marginBottom: 4 }}>Tip: Aadhaar + Bank Passbook covers 90% of schemes</div>
                <div style={{ fontSize: 12, color: 'var(--text2)' }}>Most government schemes require only Aadhaar and a bank account. You can still view and follow schemes you don't have all documents for yet.</div>
              </div>
            </div>
          </div>
        )}

        {/* Navigation */}
        <div className="step-nav">
          <button
            className="btn btn-ghost"
            onClick={() => setStep(s => s - 1)}
            disabled={step === 0}
          >
            <ChevronLeft size={16} /> Back
          </button>
          <div style={{ display: 'flex', gap: 2 }}>
            {STEPS.map((_, i) => (
              <div key={i} className={`dot ${i === step ? 'dot-active' : ''}`} />
            ))}
          </div>
          {step < STEPS.length - 1 ? (
            <button
              className="btn btn-primary"
              onClick={() => setStep(s => s + 1)}
              disabled={!canProceed}
            >
              Next <ChevronRight size={16} />
            </button>
          ) : (
            <button className="btn btn-primary" onClick={save}>
              <Save size={16} /> Save & Find Schemes
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
