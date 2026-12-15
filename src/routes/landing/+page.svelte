
<script>
 import * as m from '$lib/paraglide/messages.js';
 import {
  ArrowUpRight, ArrowRight, Search, BriefcaseBusiness, Users,
  MessageCircle, Star, ShieldCheck, MapPin, ChevronDown,
  Wrench, Zap, Paintbrush, Construction, Trees, Sparkles,
  Monitor, Hammer, House
 } from '@lucide/svelte';

 let { data } = $props();

 const categoryTranslations = {
  sanitaer: {
   name: m.landing_sanitaer_name(),
   description: m.landing_sanitaer_description(),
   examples: [m.landing_sanitaer_example1(), m.landing_sanitaer_example2(), m.landing_sanitaer_example3()]
  },
  elektrotechnik: {
   name: m.landing_elektrotechnik_name(),
   description: m.landing_elektrotechnik_description(),
   examples: [m.landing_elektrotechnik_example1(), m.landing_elektrotechnik_example2(), m.landing_elektrotechnik_example3()]
  },
  malerarbeiten: {
   name: m.landing_malerarbeiten_name(),
   description: m.landing_malerarbeiten_description(),
   examples: [m.landing_malerarbeiten_example1(), m.landing_malerarbeiten_example2(), m.landing_malerarbeiten_example3()]
  },
  bau: {
   name: m.landing_bau_name(),
   description: m.landing_bau_description(),
   examples: [m.landing_bau_example1(), m.landing_bau_example2(), m.landing_bau_example3()]
  },
  holzarbeiten: {
   name: m.landing_holzarbeiten_name(),
   description: m.landing_holzarbeiten_description(),
   examples: [m.landing_holzarbeiten_example1(), m.landing_holzarbeiten_example2(), m.landing_holzarbeiten_example3()]
  },
  garten: {
   name: m.landing_garten_name(),
   description: m.landing_garten_description(),
   examples: [m.landing_garten_example1(), m.landing_garten_example2(), m.landing_garten_example3()]
  },
  reinigung: {
   name: m.landing_reinigung_name(),
   description: m.landing_reinigung_description(),
   examples: [m.landing_reinigung_example1(), m.landing_reinigung_example2(), m.landing_reinigung_example3()]
  },
  design: {
   name: m.landing_design_name(),
   description: m.landing_design_description(),
   examples: [m.landing_design_example1(), m.landing_design_example2(), m.landing_design_example3()]
  },
  digital: {
   name: m.landing_digital_name(),
   description: m.landing_digital_description(),
   examples: [m.landing_digital_example1(), m.landing_digital_example2(), m.landing_digital_example3()]
  }
 };

 let categories = $derived(
  data.categories.map(category => ({
   ...category,
   ...categoryTranslations[category.slug]
  }))
 );

 const categoryIcons = [
  Wrench, Zap, Paintbrush, Construction, Hammer,
  Trees, Sparkles, Paintbrush, Monitor
 ];

 const categoryImages = [
  'https://images.unsplash.com/photo-1607472586893-edb57bdc0e39?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1562259949-e8e7689d7828?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1503387762-592deb58ef4e?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1601058268499-e5266a7c8b47?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1416879595882-3373a0480b5b?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1541961017774-22349e4a1262?auto=format&fit=crop&w=900&q=80',
  'https://images.unsplash.com/photo-1498050108023-c5249f4df085?auto=format&fit=crop&w=900&q=80'
 ];

 let openFaq = $state(null);
 let searchQuery = $state('');

 let faqs = $derived([
  { question: m.landing_faq1_question(), answer: m.landing_faq1_answer() },
  { question: m.landing_faq2_question(), answer: m.landing_faq2_answer() },
  { question: m.landing_faq3_question(), answer: m.landing_faq3_answer() },
  { question: m.landing_faq4_question(), answer: m.landing_faq4_answer() },
  { question: m.landing_faq5_question(), answer: m.landing_faq5_answer() },
  { question: m.landing_faq6_question(), answer: m.landing_faq6_answer() },
  { question: m.landing_faq7_question(), answer: m.landing_faq7_answer() }
 ]);
</script>

<svelte:head>
 <title>{m.landing_seo_title()}</title>
 <meta name="description" content={m.landing_seo_description()} />
 <meta name="keywords" content={m.landing_seo_keywords()} />
 <meta name="robots" content="index, follow" />
 <meta property="og:title" content={m.landing_seo_title()} />
 <meta property="og:description" content={m.landing_seo_description()} />
 <meta property="og:type" content="website" />
</svelte:head>
